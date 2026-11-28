"""Pruebas del panel remoto con los badges de demostración y sin red externa."""
from pathlib import Path

import cv2
import numpy as np
import pytest

from src.safesite import panel_nube
from src.safesite.percepcion import Deteccion


RAIZ = Path(__file__).resolve().parents[1]
CAMARA = {"X-SafeSite-Camara": "7887dca0-90e9-4114-8027-09c0bd78d06b"}


class PercepcionSintetica:
    def detectar(self, frame):
        h, w = frame.shape[:2]
        return [Deteccion(6, "Person", 0.99, [0, 0, w, h]),
                Deteccion(7, "no_helmet", 0.90, [8, 8, 40, 40])]

    def anotar(self, frame, detecciones):
        return frame.copy()


def jpeg_badge(n):
    original = cv2.imread(str(RAIZ / "badges" / f"badge_BDG-{n}.png"))
    return cv2.imencode(".jpg", original)[1].tobytes()


@pytest.fixture
def nube(monkeypatch):
    reloj = [0.0]
    monkeypatch.setattr(panel_nube, "monotonic", lambda: reloj[0])
    return panel_nube.crear_app_nube(PercepcionSintetica()), reloj


def enviar(cliente, jpeg, cabecera=CAMARA):
    return cliente.post("/camara/frame", data=jpeg, content_type="image/jpeg", headers=cabecera)


def test_camara_qr_epp_y_sesiones_separadas(nube):
    app, reloj = nube
    uno, dos = app.test_client(), app.test_client()
    assert b"/static/camara_web.js" in uno.get("/").data
    assert uno.get("/static/camara_web.js").status_code == 200
    assert uno.get("/video").status_code == 404
    assert uno.get("/badges/plantilla").mimetype == "application/pdf"
    assert uno.get("/salud").json == {"estado": "ok"}
    activo = jpeg_badge("007")
    for _ in range(3):
        reloj[0] += 0.3
        res = enviar(uno, activo)
        assert res.status_code == 200 and res.mimetype == "image/jpeg"
        assert res.headers["Cache-Control"] == "no-store"
    estado = uno.get("/estado").json
    assert estado["asistencia"]["dentro"] == 1
    assert estado["incidentes"]
    assert dos.get("/estado").json["asistencia"]["dentro"] == 0
    assert dos.get("/estado").json["incidentes"] == []
    assert dos.get("/badge/estado").json == []
    negro = cv2.imencode(".jpg", np.zeros((256, 256, 3), np.uint8))[1].tobytes()
    for frame in (negro, negro, activo):
        reloj[0] += 0.3
        assert enviar(uno, frame).status_code == 200
    assert uno.get("/estado").json["asistencia"]["dentro"] == 0
    reloj[0] += 0.3
    assert enviar(dos, jpeg_badge("008")).status_code == 200
    assert dos.get("/estado").json["asistencia"]["dentro"] == 0
    assert not dos.post("/badge/marcar/BDG-008/entrada").json["ok"]
    assert dos.post("/whatsapp/toggle").json["whatsapp_modo"] == "DESHABILITADO"


def test_limites_y_solicitudes_de_otro_origen(nube):
    app, reloj = nube
    c = app.test_client()
    assert enviar(c, b"no jpeg").status_code == 400
    assert enviar(c, b"x" * (512 * 1024 + 1)).status_code == 413
    assert c.post("/camara/frame", data=b"abc", content_type="text/plain").status_code == 415
    assert enviar(c, b"", {**CAMARA, "Sec-Fetch-Site": "cross-site"}).status_code == 403
    jpeg = jpeg_badge("007")
    assert enviar(c, jpeg).status_code == 200
    assert enviar(c, jpeg).status_code == 429
    reloj[0] += 0.3
    assert enviar(c, jpeg, {"X-SafeSite-Camara": "7887dca0-90e9-4114-8027-09c0bd78d06c"}).status_code == 409


def test_devuelve_solo_marcas_para_el_video_local(nube, monkeypatch):
    app, _ = nube
    c = app.test_client()
    pagina = c.get("/").data
    assert b'<video class="video" id="video-web"' in pagina
    assert b'id="marcas-web"' in pagina
    jpeg = jpeg_badge("007")

    def no_jpeg(*args, **kwargs):
        pytest.fail("La respuesta de marcas no debe codificar un fotograma")

    monkeypatch.setattr(panel_nube.PanelSafeSite, "frame_jpeg", no_jpeg)
    respuesta = enviar(c, jpeg, {**CAMARA, "Accept": "application/json"})
    assert respuesta.status_code == 200
    datos = respuesta.json
    assert datos["ancho"] == 500 and datos["alto"] == 700
    assert {m["tipo"] for m in datos["marcas"]} == {"persona", "falta", "qr"}
    assert len(respuesta.data) < len(jpeg) / 10
    assert c.get("/estado").json["asistencia"]["dentro"] == 1


def test_expira_sesion_sin_compartir_sus_marcaciones(monkeypatch):
    reloj = [0.0]
    monkeypatch.setattr(panel_nube, "monotonic", lambda: reloj[0])
    app = panel_nube.crear_app_nube(PercepcionSintetica(), limite_sesiones=1, caducidad_s=10)
    uno, dos = app.test_client(), app.test_client()
    assert enviar(uno, jpeg_badge("007")).status_code == 200
    assert dos.get("/estado").json["asistencia"]["dentro"] == 0
    lleno = enviar(dos, jpeg_badge("007"))
    assert lleno.status_code == 429 and lleno.headers["Retry-After"] == "5"
    reloj[0] += 11.0
    assert uno.get("/estado").json["asistencia"]["dentro"] == 0
    assert enviar(dos, jpeg_badge("007")).status_code == 200


def test_lectores_no_ocupan_cupo_ni_reviven_sesion(monkeypatch):
    reloj = [0.0]
    monkeypatch.setattr(panel_nube, "monotonic", lambda: reloj[0])
    app = panel_nube.crear_app_nube(PercepcionSintetica(), limite_sesiones=1)
    uno, dos = app.test_client(), app.test_client()
    assert b"body data-sin-whatsapp" in uno.get("/").data
    assert uno.get("/favicon.ico").status_code == 200
    for _ in range(12):  # Cada visitante distinto solo consulta.
        c = app.test_client()
        assert c.get("/estado").status_code == 200
        assert c.get("/badge/estado").status_code == 200
    frame = jpeg_badge("007")
    assert enviar(uno, frame).status_code == 200
    reloj[0] += 16.0
    assert uno.get("/estado").json["asistencia"]["dentro"] == 1
    assert enviar(dos, jpeg_badge("008")).status_code == 200
    assert uno.get("/estado").json["asistencia"]["dentro"] == 0
    assert dos.get("/estado").json["asistencia"]["dentro"] == 0
