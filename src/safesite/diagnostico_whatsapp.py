"""Comprueba WhatsApp Cloud API; solo envía si se indica --enviar."""
import argparse
import os
import socket

import requests

from .actuarios import ActuadorWhatsApp


def _mensaje_error(resp):
    """Reporta códigos de Meta sin mostrar tokens, IDs ni cuerpos de respuesta."""
    try:
        error = resp.json().get("error", {})
    except ValueError:
        error = {}
    codigos = ", ".join(f"{k}={error[k]}" for k in ("code", "error_subcode")
                        if isinstance(error.get(k), int))
    return f"HTTP {resp.status_code}" + (f" ({codigos})" if codigos else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enviar", action="store_true",
                        help="envía un único texto real al destinatario configurado")
    parser.add_argument("--puerto-bot", type=int, default=8000)
    args = parser.parse_args()
    with socket.socket() as sock:
        sock.settimeout(2)
        escucha = sock.connect_ex(("127.0.0.1", args.puerto_bot)) == 0
    print(f"Puerto local {args.puerto_bot}: "
          + ("hay un servicio; comprobar INFO desde el teléfono"
             if escucha else "sin servicio escuchando"))

    wa = ActuadorWhatsApp()
    if wa.modo != "ENVIO-REAL":
        print("Falta configurar token, ID de teléfono o destinatario.")
        return 1
    base = f"https://graph.facebook.com/{wa.API_VERSION}"
    try:
        resp = requests.get(f"{base}/{wa.phone_id}", headers=wa._headers(),
                            params={"fields": "id"}, timeout=15)
        if not resp.ok:
            print(f"Meta rechazó la consulta del teléfono: {_mensaje_error(resp)}.")
            return 1
        print("Meta acepta el token para consultar el teléfono emisor.")
        app_id, waba_id = (os.getenv(k) for k in ("WHATSAPP_APP_ID", "WHATSAPP_WABA_ID"))
        if app_id and waba_id:
            try:
                resp = requests.get(f"{base}/{waba_id}/subscribed_apps",
                                    headers=wa._headers(), timeout=15)
                if resp.ok:
                    items = resp.json().get("data", [])
                    inscrita = any(str((a.get("whatsapp_business_api_data") or a).get("id")) == app_id
                                   for a in items)
                    print("Suscripción WABA: " + ("app encontrada."
                          if inscrita else "app no encontrada en la respuesta de Meta."))
                else:
                    print(f"Suscripción WABA no verificada: {_mensaje_error(resp)}.")
            except (requests.RequestException, ValueError):
                print("Suscripción WABA no verificada: respuesta no disponible.")
        if args.enviar:
            wa.enviar_texto("SafeSite · Notificación de prueba. No hay un incidente real.")
            print("Meta aceptó el envío. Confirma la llegada en el teléfono.")
        else:
            print("No se enviaron mensajes. Usa --enviar para probar la recepción.")
    except requests.HTTPError as exc:
        print(f"Meta rechazó el envío: {_mensaje_error(exc.response)}.")
        return 1
    except (requests.RequestException, ValueError, KeyError, IndexError):
        print("No se pudo completar la consulta o el envío. Revisa la conexión y vuelve a probar.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
