"""Reconocimientos de demostración con fotos del split de test, sin actuadores."""
import base64
from pathlib import Path
import secrets
from threading import Lock
from time import time
from types import SimpleNamespace

import cv2

from . import config
from .actuarios import ActuadorWhatsApp

FOTOS = Path(__file__).with_name("muestras_test")
FOTO_INICIAL = "24b4a30ad55bcdfc14fac14d80fee657.jpg"


class Simulacion:
    def __init__(self):
        self.lock = Lock()
        self.estado = {"version": "", "tipo": None}
        self.primera = True

    def limpiar(self, panel, version):
        with self.lock:
            if version != self.estado["version"]:
                return {"error": "La prueba cambió. Consulta su estado antes de continuar."}, 409
            if self.estado["tipo"] == "entrada" and panel.registro.esta_dentro(self.estado["badge"]):
                return {"error": "Primero registra la salida para cerrar la jornada."}, 409
            self.estado = {"version": secrets.token_hex(12), "tipo": None}
            return self.estado, 200

    def reconocer(self, panel, version):
        with self.lock:
            anterior = self.estado
            if version != anterior["version"]:
                return {"error": "La prueba cambió. Consulta su estado antes de continuar."}, 409
            salir = anterior["tipo"] == "entrada"
            if salir:
                badge = anterior["badge"]
                if panel.registro.esta_dentro(badge) and not panel.badge_marcar(badge, "salida")["ok"]:
                    return {"error": "No se pudo marcar la salida de esta credencial."}, 409
                datos = {**anterior, "tipo": "salida"}
            else:
                disponibles = panel.registro.badges_disponibles()
                fotos = sorted(FOTOS.glob("*.jpg"))
                if not disponibles:
                    return {"error": "No hay credenciales activas fuera de la obra para iniciar una prueba."}, 409
                if not fotos:
                    return {"error": "No hay fotos de test disponibles en este panel."}, 503
                foto = FOTOS / FOTO_INICIAL if self.primera else secrets.choice(fotos)
                if not foto.is_file():
                    return {"error": "Falta la foto inicial de demostración."}, 503
                frame = cv2.imread(str(foto))
                if frame is None:
                    return {"error": "No se pudo abrir la foto de test. Intenta otra vez."}, 503
                agente = panel.agente
                detecciones = agente.razonamiento.filtrar_por_clase(agente.percepcion.detectar(frame))
                faltas = sorted({d.cls_id for d in detecciones if d.cls_id in config.CLASES_INCUMPLIMIENTO})
                if self.primera and not faltas:
                    return {"error": "La foto inicial no produjo una falta con este modelo y perfil."}, 503
                incidentes = [SimpleNamespace(clase_id=clase, clase=config.NOMBRES_CLASES[clase],
                                              zona=panel.zona, t_confirmacion=time(),
                                              origen_ultimo_frame="", credencial=None)
                              for clase in faltas]
                mensaje = ActuadorWhatsApp._caption_lote(incidentes) if incidentes else None
                anotada = agente.percepcion.anotar(frame, detecciones)
                ok, jpeg = cv2.imencode(".jpg", anotada, [cv2.IMWRITE_JPEG_QUALITY, 80])
                if not ok:
                    return {"error": "No se pudo mostrar la foto anotada."}, 503
                badge = secrets.choice(disponibles)
                emp = panel.registro.empleado_por_badge(badge)
                nombre = emp.get("nombre") or emp["id_empleado"]
                if not panel.badge_marcar(badge, "entrada")["ok"]:
                    return {"error": "La credencial ya no está disponible. Vuelve a intentarlo."}, 409
                datos = {"tipo": "entrada", "badge": badge, "nombre": nombre,
                         "foto": foto.name, "jpeg": base64.b64encode(jpeg).decode("ascii"),
                         "mensaje_whatsapp": mensaje}
                with panel.lock:
                    panel.badges_activos[badge] = {
                        "datos": {"badge_id": badge, "nombre": nombre, "puesto": emp["puesto"],
                                  "id_empleado": emp["id_empleado"], "turno": emp["id_turno"],
                                  "estado_badge": "activo", "activo": True, "simulado": True,
                                  "epp": panel._estado_epp(detecciones)},
                        "ultima_deteccion": 0}
                self.primera = False
            self.estado = {**datos, "version": secrets.token_hex(12)}
            return self.estado, 200
