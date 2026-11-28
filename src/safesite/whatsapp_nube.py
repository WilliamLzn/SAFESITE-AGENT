"""WhatsApp operativo: historial Firestore, entrega con Cloud Tasks e INFO."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import os
from time import time
from uuid import uuid4

import cv2

from . import config
from .actuarios import ActuadorBase, ActuadorWhatsApp


class RepositorioWhatsApp:
    def __init__(self):
        from google.cloud import firestore

        self.firestore = firestore
        self.db = firestore.Client(project=os.environ["SAFESITE_PROJECT"],
                                   database=os.environ["SAFESITE_FIRESTORE_DATABASE"])

    def guardar_incidentes(self, incidentes):
        lote = self.db.batch()
        for inc in incidentes:
            lote.set(self.db.collection("incidentes").document(), inc.como_dict())
        lote.commit(timeout=4)

    @property
    def historial(self):
        ultimo = self.db.collection("incidentes").order_by(
            "t_confirmacion", direction=self.firestore.Query.DESCENDING).limit(1)
        return [d.to_dict() for d in ultimo.stream(timeout=4)]

    def reservar_info(self, mensaje_id):
        from google.api_core.exceptions import AlreadyExists

        clave = sha256(mensaje_id.encode()).hexdigest()
        referencia = self.db.collection("solicitudes_info").document(clave)
        try:
            referencia.create({"fecha": self.firestore.SERVER_TIMESTAMP}, timeout=4)
        except AlreadyExists:
            return False
        return True

    def preparar(self, clave, trabajo):
        self.db.collection("envios").document(clave).create(
            dict(trabajo, estado="en_cola", fecha=self.firestore.SERVER_TIMESTAMP,
                 expira=datetime.now(timezone.utc) + timedelta(days=7)), timeout=4)

    def cerrar(self, clave, estado):
        self.db.collection("envios").document(clave).update(
            {"estado": estado, "foto": self.firestore.DELETE_FIELD}, timeout=4)

    def reclamar(self, clave):
        """Reserva una única entrega y aplica los límites al canal completo."""
        envio = self.db.collection("envios").document(clave)
        control = self.db.collection("canal").document("limites")
        ahora = time()

        @self.firestore.transactional
        def reservar(tx):
            trabajo = envio.get(transaction=tx).to_dict()
            if not trabajo or trabajo.get("estado") != "en_cola":
                return None
            datos = control.get(transaction=tx).to_dict() or {}
            envios = [t for t in datos.get("envios", []) if ahora - t < 3600]
            vencido = ahora - datos.get("ultimo", 0) >= config.COOLDOWN_GLOBAL_S
            permitido = len(envios) < config.MAX_MENSAJES_HORA and (vencido or trabajo["manual"])
            tx.update(envio, {"estado": "procesando" if permitido else "suprimido",
                              "foto": self.firestore.DELETE_FIELD})
            if not permitido:
                return None
            tx.set(control, {"ultimo": ahora, "envios": [*envios, ahora]})
            return trabajo

        return reservar(self.db.transaction(max_attempts=3))


class ColaWhatsApp:
    def __init__(self, repositorio, cliente=None):
        if cliente is None:
            from google.cloud import tasks_v2

            cliente = tasks_v2.CloudTasksClient()
        self.cliente = cliente
        self.repositorio = repositorio
        self.ruta = os.environ["SAFESITE_WHATSAPP_QUEUE"]
        self.url = os.environ["SAFESITE_PANEL_URL"].rstrip("/")
        self.identidad = os.environ["SAFESITE_TASKS_IDENTITY"]

    def encolar(self, trabajo):
        clave = uuid4().hex
        self.repositorio.preparar(clave, trabajo)
        try:
            self.cliente.create_task(request={
                "parent": self.ruta,
                "task": {"name": f"{self.ruta}/tasks/{clave}",
                         "http_request": {"url": f"{self.url}/interno/whatsapp/{clave}",
                                          "http_method": "POST",
                                          "oidc_token": {"service_account_email": self.identidad,
                                                         "audience": self.url}}},
            }, timeout=4)
        except Exception:
            self.repositorio.cerrar(clave, "encolado_no_confirmado")
            raise
        return clave


class CanalWhatsAppNube(ActuadorBase):
    modo = "ENVIO-EN-COLA"

    def __init__(self, repositorio, cola):
        self.repositorio, self.cola = repositorio, cola
        self.activo = False

    def alertar_lote(self, incidentes, frame_anotado=None, ruta_frame=None, forzar=False):
        try:
            if not forzar:
                self.repositorio.guardar_incidentes(incidentes)
                if not self.activo:
                    return None
            texto = ActuadorWhatsApp._caption_lote(incidentes, incluir_foto=False)
            trabajo = {"texto": texto, "manual": forzar}
            if frame_anotado is not None:
                ok, jpg = cv2.imencode(".jpg", frame_anotado, [cv2.IMWRITE_JPEG_QUALITY, 80])
                if ok and jpg.nbytes <= 700_000:
                    trabajo.update(foto=jpg.tobytes(),
                                   caption=ActuadorWhatsApp._caption_lote(incidentes))
            return self.cola.encolar(trabajo)
        except Exception:
            print("WhatsApp nube: no se pudo registrar o encolar un incidente.", flush=True)
            return None

    def enviar_texto(self, texto):
        return self.cola.encolar({"texto": texto, "manual": True})


def despachar(repositorio, whatsapp, clave):
    trabajo = repositorio.reclamar(clave)
    if trabajo is None:
        return
    estado = "no_confirmado"
    try:
        if trabajo.get("foto"):
            try:
                media = whatsapp.subir_imagen_bytes(trabajo["foto"])
            except Exception:
                # Si no se subió el medio, todavía no se envió ningún mensaje.
                whatsapp.enviar_texto(trabajo["texto"])
            else:
                whatsapp.enviar_imagen(media, trabajo["caption"])
        else:
            whatsapp.enviar_texto(trabajo["texto"])
        estado = "aceptado_por_meta"
    except Exception:
        # No reintentar un envío ambiguo: podría duplicar un mensaje aceptado.
        print("WhatsApp nube: Meta no confirmó el envío.", flush=True)
    repositorio.cerrar(clave, estado)


def _actuador():
    actuador = ActuadorWhatsApp()
    if actuador.modo != "ENVIO-REAL":
        raise RuntimeError("Faltan credenciales de WhatsApp en Secret Manager")
    return actuador


def crear_panel_operativo():
    from .panel_nube import crear_app_nube

    repo = RepositorioWhatsApp()
    cola = ColaWhatsApp(repo)
    wa = _actuador()
    return crear_app_nube(canal_factory=lambda: CanalWhatsAppNube(repo, cola),
                          despachar_whatsapp=lambda clave: despachar(repo, wa, clave),
                          cola_whatsapp=cola.ruta.rsplit("/", 1)[-1])


def crear_webhook_nube():
    from .webhook_whatsapp import crear_webhook

    repo = RepositorioWhatsApp()
    return crear_webhook(_actuador(), os.environ["WHATSAPP_APP_SECRET"],
                         os.environ["WEBHOOK_VERIFY_TOKEN"], memoria=repo,
                         reservar_mensaje=repo.reservar_info)
