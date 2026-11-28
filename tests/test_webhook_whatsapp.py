"""Valida firma, destinatario y estado sin salir a la red."""
import hmac
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.safesite.webhook_whatsapp import crear_webhook


def test_webhook_whatsapp(capsys):
    wa = SimpleNamespace(destinatario="1234", phone_id="555", enviar_texto=Mock())
    cliente = crear_webhook(wa, "secreto", "verificar",
                            SimpleNamespace(historial=[])).test_client()
    reto = {"hub.mode": "subscribe", "hub.verify_token": "verificar", "hub.challenge": "123"}
    assert cliente.get("/webhook", query_string=reto).data == b"123"
    assert cliente.get("/webhook", query_string={**reto, "hub.verify_token": "otro"}).status_code == 403
    valor = {
        "metadata": {"phone_number_id": "555"},
        "messages": [
            {"id": "otro", "from": "888", "type": "text", "text": {"body": "INFO"}},
            {"id": "bien", "from": "1234", "type": "text", "text": {"body": "info"}},
        ],
        "statuses": [{"status": "failed", "errors": [{"code": 131047}]}],
    }
    cuerpo = json.dumps({"object": "whatsapp_business_account", "entry": [
        {"changes": [{"field": "messages", "value": valor}]}
    ]}).encode()
    assert cliente.post("/webhook", data=cuerpo).status_code == 403
    wa.enviar_texto.assert_not_called()
    firma = "sha256=" + hmac.digest(b"secreto", cuerpo, "sha256").hex()
    for _ in range(2):
        resp = cliente.post("/webhook", data=cuerpo, content_type="application/json",
                            headers={"X-Hub-Signature-256": firma})
        assert resp.status_code == 200
    wa.enviar_texto.assert_called_once()
    assert "INFO recibido" in wa.enviar_texto.call_args.args[0]
    assert "131047" in capsys.readouterr().out


def test_webhook_indica_que_variable_falta():
    with pytest.raises(ValueError, match=r"Falta configurar en \.env: WEBHOOK_VERIFY_TOKEN\.$"):
        crear_webhook(None, "secreto", "")
