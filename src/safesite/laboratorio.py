"""Pruebas aisladas del agente: sin cámara ni notificaciones reales."""
from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from .razonamiento import Razonamiento
from . import config

ESCENARIOS = {
    "persistente": {"nombre": "Falta persistente", "secuencia": ["no_helmet"] * 4,
        "verdad": "Falta casco en toda la secuencia.",
        "analisis": "Una K mayor retrasa la confirmación; si supera los fotogramas disponibles, no se confirma."},
    "breve": {"nombre": "Falsa detección breve", "secuencia": [None, "no_helmet", None, None],
        "verdad": "La persona lleva casco: la detección aislada es un falso positivo simulado.",
        "analisis": "K=1 confirma la detección aislada; exigir observaciones consecutivas puede evitar esa alerta."},
    "oclusion": {"nombre": "Oclusión intermedia", "secuencia": ["no_helmet", "no_helmet", None, "no_helmet", "no_helmet"],
        "verdad": "Falta casco durante toda la secuencia; el detector falla en el tercer fotograma.",
        "analisis": "La ausencia intermedia reinicia la racha. Con K=3 no hay confirmación pese a la falta persistente."},
    "clase": {"nombre": "Clase equivocada", "secuencia": ["no_boots"] * 3,
        "verdad": "Falta casco, pero el detector entrega sin botas en los tres fotogramas.",
        "analisis": "La regla temporal confirma lo que recibe y no corrige una clase visual equivocada."},
}

def comparar_k(k, escenario=None):
    """Compara K con la base en observaciones ya filtradas, sin ejecutar YOLO."""
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= 10:
        raise ValueError("K debe ser un entero entre 1 y 10")
    if escenario is None:  # compatibilidad con la comparación anterior
        caso = {"nombre": "Dos detecciones consecutivas", "secuencia": ["no_helmet"] * 2,
                "verdad": "Sin etiqueta de referencia.", "analisis": "Compara la confirmación temporal."}
        base = 2
    else:
        if escenario not in ESCENARIOS:
            raise ValueError("Escenario desconocido")
        caso, base = ESCENARIOS[escenario], config.K_FRAMES_CONFIRMACION
    ids = {nombre: i for i, nombre in config.NOMBRES_CLASES.items()}
    def ejecutar(valor):
        razonamiento = Razonamiento(k_frames=valor)
        frames = []
        for indice, clase in enumerate(caso["secuencia"]):
            detecciones = [] if clase is None else [SimpleNamespace(cls_id=ids[clase], conf=0.38)]
            incidentes = razonamiento.evaluar("simulacion", indice * 0.1, detecciones)
            frames.append({"frame": indice + 1, "observacion": clase or "sin detección",
                           "confirmado": bool(incidentes),
                           "clases": [i.clase for i in incidentes]})
        return {"k": valor, "frames": frames,
                "confirmado": any(f["confirmado"] for f in frames)}
    return {"base": ejecutar(base), "comparacion": ejecutar(k),
            "escenario": caso["nombre"], "verdad": caso["verdad"], "analisis": caso["analisis"]}


PRUEBAS_ROBUSTEZ = {
    "S9": ("Frame negro", "YOLO procesa cuatro imágenes negras sin alertar."),
    "S10": ("Cámara sin dato", "Cuatro entradas vacías se registran y el agente continúa."),
    "S11": ("Imagen de un canal", "Se descartan cuatro imágenes inválidas y el agente continúa."),
    "S12": ("WhatsApp caído", "Falla el canal, pero el incidente queda en el historial."),
    "S13": ("Modelo inexistente", "El arranque aislado se rechaza y se informa el motivo."),
}


def comparar_cooldown():
    """Reproduce S6/S7 con el reloj simulado y la memoria real del agente."""
    from .memoria import Memoria

    resultados = []
    limite = config.COOLDOWN_S
    with TemporaryDirectory(prefix="safesite-cooldown-") as carpeta:
        for caso, espera, alerta_esperada in (("S6", limite / 2, False),
                                               ("S7", limite + 1, True)):
            memoria = Memoria(archivo_historial=str(Path(carpeta) / f"{caso}.jsonl"))
            razonamiento = Razonamiento()
            deteccion = [SimpleNamespace(cls_id=7, conf=0.9)]
            decisiones = []
            for t in (100.0, 100.0 + espera):
                for paso in range(razonamiento.k_frames):
                    instante = t + paso * 0.01
                    for incidente in razonamiento.evaluar(caso, instante, deteccion):
                        se_emite = memoria.debe_alertar(incidente, instante)
                        decisiones.append(se_emite)
                        if se_emite:
                            memoria.registrar_alerta(incidente, instante)
                razonamiento.evaluar(caso, instante + 0.001, [])
            resultados.append({"caso": caso, "espera_s": espera,
                               "alertas": len(memoria.historial),
                               "segunda_emitida": decisiones == [True, True],
                               "ok": decisiones == [True, alerta_esperada]})
    return {"cooldown_s": limite, "resultados": resultados}


def probar_robustez(caso, *, percepcion=None):
    """Ejecuta una prueba con un agente propio; no usa estado del panel."""
    if caso not in PRUEBAS_ROBUSTEZ:
        raise ValueError("Caso de robustez desconocido")
    import cv2
    import numpy as np
    from .actuarios import ActuadorBase, ActuadorWhatsApp
    from .agente import SafeSiteAgent
    from .percepcion import Deteccion

    class SensorSimulado:
        def detectar(self, frame):
            if caso == "S12" and frame[0, 0, 0] == 1:
                return [Deteccion(7, "no_helmet", 0.9, [268, 78, 372, 182])]
            return []

        def anotar(self, frame, filtradas):
            return frame

    class Registro(ActuadorBase):
        def __init__(self):
            self.total = 0

        def alertar_lote(self, incidentes, **_):
            self.total += len(incidentes)

    class WhatsAppCaido(ActuadorWhatsApp):
        def __init__(self):
            super().__init__()
            self.token = self.phone_id = self.destinatario = "simulado"
            self.intentos = []

        def _post(self, ruta, **_):
            self.intentos.append(ruta)
            raise ConnectionError("Caída simulada; ninguna llamada salió a la red")

    nombre, esperado = PRUEBAS_ROBUSTEZ[caso]
    pasos = []

    def paso(vista, titulo, texto, **datos):
        pasos.append(dict(vista=vista, titulo=titulo, texto=texto, **datos))

    resultado = {"caso": caso, "nombre": nombre, "esperado": esperado, "pasos": pasos}
    with TemporaryDirectory(prefix="safesite-lab-") as carpeta:
        if caso == "S13":
            paso("modelo", "Buscando el modelo", "El agente de prueba intenta abrir modelo-inexistente.pt.")
            try:
                SafeSiteAgent(ruta_modelo=str(Path(carpeta) / "modelo-inexistente.pt"))
            except FileNotFoundError:
                paso("modelo", "Arranque rechazado", "El archivo no existe. El panel sigue disponible.")
                return dict(resultado, ok=True, detalle="FileNotFoundError controlado: "
                            "no se encontró el modelo. El laboratorio sigue disponible.")
            paso("modelo", "Arranque inesperado", "El agente no rechazó el modelo inexistente.")
            return dict(resultado, ok=False, detalle="El arranque no rechazó el modelo inexistente.")

        registro, canal = Registro(), WhatsAppCaido() if caso == "S12" else None
        agente = SafeSiteAgent(
            device="cpu", percepcion=percepcion if caso == "S9" else SensorSimulado(),
            actuadores=[registro, canal] if canal else [registro],
            guardar_frames=canal is not None,
            archivo_historial=str(Path(carpeta) / "historial.jsonl"),
        )
        negro = np.zeros((480, 640, 3), dtype=np.uint8)
        frame = negro
        if caso == "S10":
            frame = None
        elif caso == "S11":
            frame = np.empty(negro.shape[:2], dtype=np.uint8)
            for banda, nivel in zip(np.hsplit(frame, 8), range(24, 256, 32)):
                banda[:] = nivel
        elif caso == "S12":
            frame = np.full_like(negro, (64, 58, 52))
            cv2.circle(frame, (320, 130), 52, (135, 176, 214), -1)
            cv2.ellipse(frame, (320, 370), (120, 162), 0, 0, 360, (49, 120, 213), -1)
            frame[0, 0, 0] = 1  # activa la detección inyectada
        if frame is not None:
            codificado, jpg = cv2.imencode(".jpg", frame)
            if codificado:
                resultado["fotograma_jpeg"] = b64encode(jpg.tobytes()).decode("ascii")
        vista = "sin-dato" if caso == "S10" else "fotograma"
        nombres_entrada = {"S9": "Señal negra", "S10": "Sin señal: no llegó ningún fotograma",
                           "S11": "Entrada de 1 canal", "S12": "Escena sintética: falta casco"}
        cantidad = max(4, config.K_FRAMES_CONFIRMACION) if canal else 4
        for indice in range(cantidad):
            descartados = agente.frames_fallidos
            intentos = len(canal.intentos) if canal else 0
            incidentes, filtradas = agente.procesar_frame(frame, zona=caso, t_stamp=100 + indice * 0.5)
            faltas = [config.NOMBRES_ES[d.cls_id] for d in filtradas
                      if d.cls_id in config.CLASES_INCUMPLIMIENTO]
            if agente.frames_fallidos > descartados:
                observacion = f"Entrada descartada. Fallos registrados: {agente.frames_fallidos}."
            elif incidentes:
                clases = ", ".join(config.NOMBRES_ES[i.clase_id].lower() for i in incidentes)
                observacion = f"Incumplimiento confirmado: {clases}."
            elif faltas:
                observacion = f"Posible falta: {', '.join(faltas).lower()}. Se comprueba si persiste."
            else:
                observacion = "Fotograma procesado. Sin incumplimientos observados."
            paso(vista, f"Fotograma {indice + 1} de {cantidad}", observacion,
                 entrada=nombres_entrada[caso], deteccion=bool(canal and filtradas))
            if canal:
                for intento in canal.intentos[intentos:]:
                    paso(vista, "WhatsApp no disponible",
                         "Falló la carga de la foto simulada." if intento == "media"
                         else "También falló el envío de respaldo por texto.",
                         entrada=nombres_entrada[caso], deteccion=True)
        fallos = agente.frames_fallidos
        historial = agente.memoria.historial
        procesados = len(agente.latencias_ms)
        agente.procesar_frame(negro, zona=caso, t_stamp=100 + cantidad * 0.5)
        recuperado = len(agente.latencias_ms) == procesados + 1
        esperados = 4 if caso in ("S10", "S11") else 0
        guardados = len(historial)
        if canal:
            paso("registro", "Historial de prueba",
                 "Incidente guardado: sin casco." if guardados == 1 else f"Incidentes guardados: {guardados}.")
        paso("recuperacion", "Comprobación final",
             "El agente procesó el fotograma siguiente." if recuperado
             else "El agente no procesó el fotograma siguiente.")
        ok = (fallos == esperados and recuperado
              and registro.total == guardados == (1 if canal else 0)
              and (not canal or canal.intentos == ["media", "messages"]))
        detalle = (f"{cantidad} fotogramas de prueba · {fallos} descartes · "
                   f"incidentes guardados: {guardados} · "
                   f"fotograma posterior {'procesado' if recuperado else 'no procesado'}.")
        if canal:
            detalle += " Intentos HTTP simulados: " + ", ".join(canal.intentos) + "."
            if historial:
                detalle += " Historial aislado: " + ", ".join(i["clase"] for i in historial) + "."
        return dict(resultado, ok=ok, detalle=detalle)
