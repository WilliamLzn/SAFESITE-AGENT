"""Webhook local para confirmar entregas y responder INFO al supervisor."""
import argparse
from collections import OrderedDict
import hmac
import logging
import os
from threading import Lock

from flask import Flask, request

from . import config
from .actuarios import ActuadorWhatsApp
from .memoria import Memoria


def crear_webhook(whatsapp, secreto, token_verificacion, memoria=None, reservar_mensaje=None):
    faltantes = [nombre for nombre, valor in (("WHATSAPP_APP_SECRET", secreto),
                 ("WEBHOOK_VERIFY_TOKEN", token_verificacion)) if not (valor or "").strip()]
    if faltantes:
        raise ValueError(f"Falta configurar en .env: {', '.join(faltantes)}.")
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    memoria = memoria if memoria is not None else Memoria()
    destinatario = (whatsapp.destinatario or "").lstrip("+")
    procesados = OrderedDict()
    bloqueo = Lock()

    @app.get("/salud")
    def salud():
        return {"estado": "ok"}

    @app.get("/webhook")
    def verificar():
        token = request.args.get("hub.verify_token", "").encode()
        reto = request.args.get("hub.challenge", "")
        if (request.args.get("hub.mode") == "subscribe" and reto
                and hmac.compare_digest(token, token_verificacion.encode())):
            return reto, 200, {"Content-Type": "text/plain"}
        return "", 403

    @app.post("/webhook")
    def recibir():
        firma = request.headers.get("X-Hub-Signature-256", "").encode()
        digest = hmac.digest(secreto.encode(), request.get_data(), "sha256").hex()
        if not hmac.compare_digest(firma, f"sha256={digest}".encode()):
            return "", 403
        evento = request.get_json(silent=True)
        if not isinstance(evento, dict) or evento.get("object") != "whatsapp_business_account":
            return "", 400
        for entrada in evento.get("entry", []):
            for cambio in entrada.get("changes", []):
                valor = cambio.get("value") or {}
                if (cambio.get("field") != "messages"
                        or valor.get("metadata", {}).get("phone_number_id") != whatsapp.phone_id):
                    continue
                for estado in valor.get("statuses", []):
                    nombre = estado.get("status")
                    if nombre in ("sent", "delivered", "read", "failed"):
                        codigos = [e["code"] for e in estado.get("errors", [])
                                   if isinstance(e.get("code"), int)]
                        print(f"WhatsApp: {nombre}" + (f" (códigos {codigos})" if codigos else ""),
                              flush=True)
                for mensaje in valor.get("messages", []):
                    texto = (mensaje.get("text") or {}).get("body", "").strip()
                    msg_id = mensaje.get("id")
                    if (not msg_id or mensaje.get("from") != destinatario
                            or mensaje.get("type") != "text" or texto.casefold() != "info"):
                        continue
                    try:
                        if reservar_mensaje is not None:
                            if not reservar_mensaje(msg_id):
                                continue
                        else:
                            with bloqueo:
                                if msg_id in procesados:
                                    continue
                                procesados[msg_id] = None
                                if len(procesados) > 512:
                                    procesados.popitem(last=False)
                        historial = memoria.historial
                        if historial:
                            ultimo = historial[-1]
                            clase = config.NOMBRES_ES.get(ultimo.get("clase_id"), ultimo["clase"])
                            respuesta = (f"SafeSite · Último incidente: {clase}. "
                                         f"Zona: {ultimo['zona']}.")
                            if "t_confirmacion" in ultimo and "t_inicio_deteccion" in ultimo:
                                duracion = ultimo["t_confirmacion"] - ultimo["t_inicio_deteccion"]
                                respuesta += f" Confirmación en {duracion:.2f} s."
                            credencial = ultimo.get("credencial_observada")
                            if credencial:
                                identificador = " · ".join(credencial[k] for k in
                                    ("nombre", "id_empleado", "badge_id") if credencial.get(k))
                                respuesta += (f"\nCredencial observada: {identificador}."
                                              "\nConfirma manualmente la identidad de quien porta la credencial.")
                            else:
                                respuesta += "\nSin credencial asociada."
                        else:
                            respuesta = "SafeSite · INFO recibido. No hay incidentes en el historial."
                        whatsapp.enviar_texto(respuesta)
                        print("WhatsApp: Meta aceptó la respuesta a INFO.", flush=True)
                    except Exception:
                        app.logger.warning("No se pudo responder a INFO.")
        return "", 200

    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    whatsapp = ActuadorWhatsApp()
    if whatsapp.modo != "ENVIO-REAL":
        parser.error("Faltan credenciales del canal WhatsApp.")
    try:
        app = crear_webhook(whatsapp, os.getenv("WHATSAPP_APP_SECRET"),
                            os.getenv("WEBHOOK_VERIFY_TOKEN"))
    except ValueError as exc:
        parser.error(str(exc))
    # La verificación GET incluye un secreto en la query: no registrar URLs.
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    app.run(host="127.0.0.1", port=args.port, threaded=True,
            use_reloader=False, debug=False)


if __name__ == "__main__":
    main()
