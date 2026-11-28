"""Primera revisión Cloud Run: cámara web y estado de demostración aislado."""
from dataclasses import dataclass, field
from io import BytesIO
import os
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic, time

import cv2
import numpy as np
from PIL import Image
from flask import Response, g, jsonify, request, session

from .asistencia import RegistroAsistencia
from .badge_reader import LecturaBadge, LectorBadgeQR
from .panel import PanelSafeSite, crear_app
from .percepcion import Percepcion


def nomina_demo():
    return {
        "empleados": {
            **{f"BDG-{n}": {"badge": f"BDG-{n}", "id_empleado": f"EMP-{n}", "nombre": f"Demo {n}",
                             "estado_badge": "activo", "id_turno": "MANANA", "puesto": puesto}
               for n, puesto in (("007", "demostración"), ("009", "electricista"), ("010", "soldador"))},
            "BDG-008": {"badge": "BDG-008", "id_empleado": "EMP-008", "nombre": "Demo 008",
                        "estado_badge": "bloqueado", "id_turno": "MANANA", "puesto": "demostración"},
        },
        "turnos": {"MANANA": {"id_turno": "MANANA", "inicio": "06:00", "fin": "14:00"}},
        "marcaciones": [], "reglas": {},
    }


class LectorWeb:
    """Decodifica durante la solicitud; no depende de CPU en segundo plano."""

    def __init__(self, registro):
        self.registro = registro
        self.lecturas = []
        self.visibles = {}
        self.ultimo = 0.0

    def encolar_frame(self, frame):
        self.lecturas, self.visibles = [], {}
        datos, puntos = LectorBadgeQR._intentar_decodificar(frame)
        codigos = datos if isinstance(datos, list) else [datos] if datos else []
        self.ultimo = time()
        for i, texto in enumerate(codigos):
            badge = LectorBadgeQR._parsear_qr(texto, self.ultimo)
            empleado = self.registro.empleado_por_badge(badge.badge_id)
            if not badge.valido or not empleado or empleado["id_empleado"] != badge.id_empleado:
                continue
            badge.nombre = empleado["nombre"]
            badge.puesto = empleado["puesto"]
            badge.turno = empleado["id_turno"]
            if empleado["estado_badge"] != "activo":
                badge.estado_badge = "bloqueado"
            elif badge.estado_badge != "activo":
                continue
            caja = LectorBadgeQR._extraer_caja(puntos, i, frame.shape)
            self.lecturas.append(LecturaBadge(badge, caja, 1.0, False))
            self.visibles[badge.badge_id] = badge

    def obtener_lecturas(self):
        return self.lecturas

    def obtener_observaciones(self):
        return [self.visibles]

    def diagnostico(self):
        return {"activo": True, "ultimo_analisis": self.ultimo, "ultimo_invalido": 0}


class DetectorCompartido:
    """Un solo modelo CPU por contenedor; los agentes no comparten rachas."""

    def __init__(self, percepcion):
        self.percepcion = percepcion
        self.lock = Lock()

    def detectar(self, frame):
        with self.lock:
            return self.percepcion.detectar(frame)

    def anotar(self, frame, detecciones):
        return self.percepcion.anotar(frame, detecciones)


@dataclass
class SesionWeb:
    panel: PanelSafeSite
    carpeta: TemporaryDirectory
    ultimo: float
    lock: Lock = field(default_factory=Lock)
    camara: str = ""
    ultimo_frame: float = float("-inf")


def crear_app_nube(percepcion=None, *, limite_sesiones=8, caducidad_s=900, seguro=None,
                   canal_factory=None, despachar_whatsapp=None, cola_whatsapp=None,
                   inactividad_cupo_s=15):
    detector = DetectorCompartido(Percepcion(device="cpu") if percepcion is None else percepcion)
    app = crear_app(None, modo_web=True, percepcion_lab=detector, mostrar_whatsapp=canal_factory is not None)
    app.config.update(SECRET_KEY=secrets.token_bytes(32), SESSION_COOKIE_NAME="safesite_panel",
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
                      SESSION_COOKIE_SECURE=bool(os.getenv("K_SERVICE")) if seguro is None else seguro,
                      MAX_CONTENT_LENGTH=512 * 1024)
    sesiones = {}
    lock = Lock()
    rutas_privadas = {
        "estado", "badge_estado", "badge_jornada_alertas", "badge_marcar", "badge_resumen",
        "badge_todos", "badge_salida_forzada", "whatsapp_toggle", "alerta_manual", "recibir_frame",
        "simular_reconocimiento", "simulacion_estado", "limpiar_simulacion",
    }
    solo_lectura = {"estado", "badge_estado", "badge_jornada_alertas", "badge_resumen", "badge_todos",
                    "simulacion_estado"}

    def nuevo_panel(carpeta, canal=None):
        ruta = Path(carpeta.name)
        registro = RegistroAsistencia(archivo_marcaciones=ruta / "marcaciones.jsonl",
                                     datos_nomina=nomina_demo())
        return PanelSafeSite("camara_web", "cpu", registro=registro, percepcion=detector,
                             lector_qr=LectorWeb(registro), modo_web=True, canal_web=canal,
                             archivo_historial=str(ruta / "incidentes.jsonl"))

    carpeta_vacia = TemporaryDirectory(prefix="safesite-lectura-")
    app.extensions["safesite_lectura"] = carpeta_vacia  # conserva la carpeta mientras vive la app
    panel_vacio = nuevo_panel(carpeta_vacia)

    def liberar_cupo(sid, actual):
        if not actual.lock.acquire(blocking=False):
            return False
        try:
            del sesiones[sid]
            actual.carpeta.cleanup()
            return True
        finally:
            actual.lock.release()

    def validar_fotograma():
        if request.mimetype != "image/jpeg":
            return jsonify(error="Se requiere un fotograma JPEG."), 415
        camara = request.headers.get("X-SafeSite-Camara", "")
        if not re.fullmatch(r"[0-9a-f-]{36}", camara):
            return jsonify(error="Identificador de cámara inválido."), 400
        try:
            with Image.open(BytesIO(request.get_data()), formats=("JPEG",)) as imagen:
                if imagen.width > 1280 or imagen.height > 1280 or imagen.width * imagen.height > 921600:
                    return jsonify(error="El fotograma debe tener como máximo 921 600 píxeles."), 413
                g.fotograma = cv2.cvtColor(np.asarray(imagen.convert("RGB")), cv2.COLOR_RGB2BGR)
        except (OSError, ValueError, Image.DecompressionBombError):
            return jsonify(error="El fotograma no se pudo leer."), 400
        g.camara_web = camara
        return None

    @app.before_request
    def preparar_sesion():
        if request.method == "POST" and request.headers.get("Sec-Fetch-Site") in {"cross-site", "same-site"}:
            return jsonify(error="Solicitud de otro origen."), 403
        if request.endpoint == "indice" and "sid" not in session:
            session["sid"] = secrets.token_urlsafe(24)
        if request.endpoint not in rutas_privadas:
            return None
        if request.endpoint == "recibir_frame":
            error = validar_fotograma()
            if error is not None:
                return error
        ahora = monotonic()
        with lock:
            for sid, anterior in tuple(sesiones.items()):
                if ahora - anterior.ultimo > caducidad_s:
                    liberar_cupo(sid, anterior)
            sid = session.get("sid")
            actual = sesiones.get(sid)
            if actual is None:
                if request.endpoint in solo_lectura or (
                        canal_factory is None and request.endpoint in {"whatsapp_toggle", "alerta_manual"}):
                    g.panel_web = panel_vacio
                    return None
                if canal_factory is None and request.endpoint not in {"recibir_frame", "simular_reconocimiento"}:
                    return jsonify(ok=False, detalle="Activa la cámara antes de marcar."), 409
                if len(sesiones) >= limite_sesiones:
                    for id_anterior, anterior in sorted(sesiones.items(), key=lambda s: s[1].ultimo):
                        if (anterior.panel.simulacion.estado["tipo"] != "entrada"
                                and ahora - anterior.ultimo >= inactividad_cupo_s
                                and liberar_cupo(id_anterior, anterior)):
                            break
                if len(sesiones) >= limite_sesiones:
                    return (jsonify(error="Todos los cupos del panel están en uso. Intenta en unos segundos."),
                            429, {"Retry-After": "5"})
                carpeta = TemporaryDirectory(prefix="safesite-web-")
                panel = nuevo_panel(carpeta, canal_factory() if canal_factory is not None else None)
                sid = sid or secrets.token_urlsafe(24)
                session["sid"] = sid
                actual = sesiones[sid] = SesionWeb(panel, carpeta, ahora)
            if not actual.lock.acquire(blocking=False):
                return jsonify(error="Procesando el fotograma anterior."), 429
            if request.endpoint not in solo_lectura and request.endpoint != "recibir_frame":
                actual.ultimo = ahora
            g.sesion_web = actual
            g.panel_web = actual.panel
        return None

    @app.after_request
    def no_cache(respuesta):
        respuesta.headers["Cache-Control"] = "no-store"
        respuesta.headers["Permissions-Policy"] = "camera=(self), microphone=()"
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        return respuesta

    @app.teardown_request
    def liberar_sesion(_):
        actual = g.pop("sesion_web", None)
        if actual is not None:
            actual.lock.release()

    @app.get("/salud")
    def salud():
        return jsonify(estado="ok")

    if despachar_whatsapp is not None:
        @app.post("/interno/whatsapp/<trabajo_id>")
        def procesar_whatsapp(trabajo_id):
            if (not re.fullmatch(r"[a-f0-9]{32}", trabajo_id)
                    or request.headers.get("X-CloudTasks-TaskName") != trabajo_id
                    or request.headers.get("X-CloudTasks-QueueName") != cola_whatsapp):
                return "", 404
            despachar_whatsapp(trabajo_id)
            return "", 204

    @app.post("/camara/frame")
    def recibir_frame():
        actual = g.sesion_web
        camara = g.camara_web
        ahora = monotonic()
        intervalo = ahora - actual.ultimo_frame
        if actual.camara not in ("", camara) and intervalo < 2.0:
            return jsonify(error="Ya hay una cámara en otra pestaña."), 409
        if intervalo < 0.15:
            return jsonify(error="Espera al siguiente fotograma."), 429
        actual.ultimo = actual.ultimo_frame = ahora
        actual.camara = camara
        enviar_marcas = request.accept_mimetypes.best == "application/json"
        resultado = actual.panel.procesar_frames([g.fotograma], enviar_marcas=enviar_marcas)
        if resultado is None:
            return jsonify(error="No se pudo producir la vista de la cámara."), 500
        if enviar_marcas:
            return jsonify(resultado)
        return Response(resultado, mimetype="image/jpeg")

    return app
