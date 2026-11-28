(() => {
  const boton = document.getElementById("camara-web");
  const estado = document.getElementById("camara-web-estado");
  const video = document.getElementById("video-web");
  const marcas = document.getElementById("marcas-web");
  const svg = "http://www.w3.org/2000/svg";
  const lienzo = document.createElement("canvas");
  const lapiz = lienzo.getContext("2d");
  let stream, intento, caducidad;
  let camara;
  const esperar = ms => new Promise(resolve => setTimeout(resolve, ms));

  function limpiarMarcas() {
    clearTimeout(caducidad);
    marcas.replaceChildren();
  }

  function dibujar(resultado, capturado) {
    limpiarMarcas();
    // Las cajas pertenecen a un fotograma anterior; no mostrar cajas vencidas.
    const restante = 950 - (performance.now() - capturado);
    if (restante <= 0) return;
    marcas.setAttribute("viewBox", `0 0 ${resultado.ancho} ${resultado.alto}`);
    for (const marca of resultado.marcas) {
      const [x1, y1, x2, y2] = marca.caja;
      if (x2 <= x1 || y2 <= y1) continue;
      const grupo = document.createElementNS(svg, "g");
      grupo.setAttribute("class", marca.tipo);
      const caja = document.createElementNS(svg, "rect");
      caja.setAttribute("x", x1);
      caja.setAttribute("y", y1);
      caja.setAttribute("width", x2 - x1);
      caja.setAttribute("height", y2 - y1);
      const texto = document.createElementNS(svg, "text");
      texto.setAttribute("x", x1 + 3);
      texto.setAttribute("y", y1 > 22 ? y1 - 5 : y1 + 18);
      texto.setAttribute("font-size", Math.max(13, resultado.ancho / 53));
      texto.textContent = marca.etiqueta;
      grupo.append(caja, texto);
      marcas.append(grupo);
    }
    caducidad = setTimeout(limpiarMarcas, restante);
  }

  function detener(mensaje = "Cámara detenida.") {
    intento?.abort();
    intento = null;
    stream?.getTracks().forEach(track => track.stop());
    stream = null;
    video.srcObject = null;
    limpiarMarcas();
    video.hidden = true;
    boton.textContent = "Activar cámara";
    estado.textContent = mensaje;
  }

  async function iniciar() {
    if (!navigator.mediaDevices?.getUserMedia) {
      estado.textContent = "Abre el panel por HTTPS o desde localhost para usar la cámara.";
      return;
    }
    const control = intento = new AbortController();
    camara ??= crypto.randomUUID();
    boton.textContent = "Detener cámara";
    estado.textContent = "Esperando permiso para usar la cámara…";
    try {
      const captura = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 960 }, height: { ideal: 540 } }, audio: false,
      });
      if (control.signal.aborted) {
        captura.getTracks().forEach(track => track.stop());
        return;
      }
      stream = captura;
      video.srcObject = captura;
      await video.play();
      if (control.signal.aborted) return;
      video.hidden = false;
      estado.textContent = "Video en vivo · iniciando análisis…";
      while (!control.signal.aborted) {
        if (!video.videoWidth || !video.videoHeight) {
          await esperar(200);
          continue;
        }
        const capturado = performance.now();
        const factor = Math.min(1, 960 / Math.max(video.videoWidth, video.videoHeight));
        lienzo.width = Math.max(1, Math.round(video.videoWidth * factor));
        lienzo.height = Math.max(1, Math.round(video.videoHeight * factor));
        lapiz.drawImage(video, 0, 0, lienzo.width, lienzo.height);
        const jpg = await new Promise(resolve => lienzo.toBlob(resolve, "image/jpeg", 0.80));
        if (control.signal.aborted) break;
        if (!jpg) throw new Error("No se pudo preparar el fotograma.");
        try {
          const respuesta = await fetch("/camara/frame", {
            method: "POST",
            headers: { "Content-Type": "image/jpeg", "Accept": "application/json",
              "X-SafeSite-Camara": camara },
            body: jpg, signal: AbortSignal.any([control.signal, AbortSignal.timeout(3500)]),
          });
          if (control.signal.aborted) break;
          if (respuesta.status === 409) {
            detener("Ya hay una cámara en otra pestaña.");
            return;
          }
          if (respuesta.status === 429) {
            const segundos = Number(respuesta.headers.get("Retry-After"));
            if (segundos > 0) {
              limpiarMarcas();
              estado.textContent = "Video en vivo · todos los cupos de análisis están en uso.";
            }
            await esperar(segundos > 0 ? Math.min(segundos, 10) * 1000 : 250);
            continue;
          }
          if (!respuesta.ok) throw new Error("Análisis no disponible");
          const resultado = await respuesta.json();
          if (control.signal.aborted) break;
          dibujar(resultado, capturado);
          estado.textContent = "Video en vivo · las marcas se actualizan con cada análisis.";
          await esperar(Math.max(0, 250 - (performance.now() - capturado)));
        } catch {
          if (control.signal.aborted) break;
          limpiarMarcas();
          estado.textContent = "Video en vivo · reconectando con el análisis…";
          await esperar(1000);
        }
      }
    } catch (error) {
      if (control.signal.aborted) return;
      const permiso = error.name === "NotAllowedError";
      detener(permiso ? "Permite el acceso a la cámara en tu navegador y vuelve a intentar."
        : error.name === "NotFoundError" ? "No se encontró una cámara."
        : error.name === "NotReadableError" ? "No se puede abrir la cámara. Comprueba si otra app la está usando."
        : error.message || "No se pudo iniciar la cámara.");
    }
  }

  boton.addEventListener("click", () => intento ? detener() : iniciar());
  window.addEventListener("pagehide", () => detener());
  document.addEventListener("visibilitychange", () => { if (document.hidden && intento) detener(); });
})();
