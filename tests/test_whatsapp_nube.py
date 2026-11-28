"""Pruebas de alertas en cola, sin Secret Manager ni envíos a Meta."""
from unittest.mock import Mock

import numpy as np

from src.safesite.razonamiento import CredencialIncidente, Incidente
from src.safesite.whatsapp_nube import CanalWhatsAppNube, ColaWhatsApp, despachar
from src.safesite.panel_nube import crear_app_nube


def incidente():
    return Incidente("obra", 7, "no_helmet", 0.9, 3, 100, 99,
                     credencial=CredencialIncidente("BDG-007", "EMP-007", "Demo"))


def test_pausa_conserva_historial_y_la_alerta_activa_usa_la_cola():
    repo, cola = Mock(), Mock()
    canal = CanalWhatsAppNube(repo, cola)
    assert not canal.activo
    assert canal.alertar_lote([incidente()]) is None
    repo.guardar_incidentes.assert_called_once()
    cola.encolar.assert_not_called()
    canal.activo = True
    canal.alertar_lote([incidente()], frame_anotado=np.zeros((150, 150, 3), dtype=np.uint8))
    trabajo = cola.encolar.call_args.args[0]
    assert "Demo · EMP-007 · BDG-007" in trabajo["caption"]
    assert trabajo["foto"].startswith(b"\xff\xd8")
    assert "Foto del momento" not in trabajo["texto"]
    assert not trabajo["manual"]


def test_tarea_envia_solo_la_referencia_y_tiene_audiencia(monkeypatch):
    monkeypatch.setenv("SAFESITE_WHATSAPP_QUEUE", "projects/p/locations/r/queues/q")
    monkeypatch.setenv("SAFESITE_PANEL_URL", "https://panel.run.app")
    monkeypatch.setenv("SAFESITE_TASKS_IDENTITY", "cuenta")
    repo, cliente = Mock(), Mock()
    cola = ColaWhatsApp(repo, cliente)
    trabajo = {"texto": "prueba", "manual": True}
    clave = cola.encolar(trabajo)
    repo.preparar.assert_called_once_with(clave, trabajo)
    http = cliente.create_task.call_args.kwargs["request"]["task"]["http_request"]
    assert http["oidc_token"]["audience"] == "https://panel.run.app"
    assert http["url"].endswith(clave) and "body" not in http


def test_despacho_no_duplica_y_solo_respalda_si_falla_la_subida():
    repo, wa = Mock(), Mock()
    trabajo = {"texto": "respaldo", "foto": b"jpeg", "caption": "con foto"}
    repo.reclamar.side_effect = [trabajo, None]
    wa.subir_imagen_bytes.side_effect = RuntimeError("sin medio")
    despachar(repo, wa, "id")
    despachar(repo, wa, "id")
    wa.enviar_texto.assert_called_once_with("respaldo")
    repo.cerrar.assert_called_once_with("id", "aceptado_por_meta")
    repo.reset_mock()
    wa.reset_mock()
    repo.reclamar.side_effect = None
    repo.reclamar.return_value = trabajo
    wa.subir_imagen_bytes.side_effect = None
    wa.subir_imagen_bytes.return_value = "id-medio"
    wa.enviar_imagen.side_effect = RuntimeError("envío ambiguo")
    despachar(repo, wa, "id")
    wa.enviar_texto.assert_not_called()
    repo.cerrar.assert_called_once_with("id", "no_confirmado")


def test_demo_no_tiene_worker_ni_whatsapp_real():
    cliente = crear_app_nube(Mock()).test_client()
    assert cliente.get("/estado").json["whatsapp_modo"] == "DESHABILITADO"
    assert cliente.post("/interno/whatsapp/" + "a" * 32).status_code == 404


def test_operativo_exige_una_tarea_valida():
    repo, cola, despachar_mock = Mock(), Mock(), Mock()
    app = crear_app_nube(Mock(),
                        canal_factory=lambda: CanalWhatsAppNube(repo, cola),
                        despachar_whatsapp=despachar_mock, cola_whatsapp="q")
    cliente = app.test_client()
    assert not cliente.get("/estado").json["whatsapp_activo"]
    assert cliente.post("/whatsapp/toggle").json["whatsapp_activo"]
    clave = "a" * 32
    ruta = f"/interno/whatsapp/{clave}"
    assert cliente.post(ruta).status_code == 404
    assert cliente.post(ruta, headers={"X-CloudTasks-TaskName": clave,
                                      "X-CloudTasks-QueueName": "q"}).status_code == 204
    despachar_mock.assert_called_once_with(clave)
