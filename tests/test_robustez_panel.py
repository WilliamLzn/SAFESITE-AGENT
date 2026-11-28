"""Escenarios de robustez y descarga, sin webcam, red ni pesos en CI."""
from types import SimpleNamespace

import pytest

from src.safesite import agente, config
from src.safesite.panel import crear_app


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    historial = tmp_path / "historial-vivo.jsonl"
    monkeypatch.setattr(config, "ARCHIVO_HISTORIAL", str(historial))
    with crear_app(None).test_client() as cliente:
        yield cliente
    assert not historial.exists()


@pytest.mark.parametrize("caso", ["S10", "S11", "S12", "S13"])
def test_robustez_sin_efectos_externos(cliente, caso, monkeypatch):
    def no_red(*args, **kwargs):
        pytest.fail("La prueba no debe tocar Meta")

    monkeypatch.setattr("requests.post", no_red)
    respuesta = cliente.post(f"/laboratorio/robustez/{caso}")
    assert respuesta.status_code == 200
    assert respuesta.json["ok"]
    datos = respuesta.json
    assert datos["pasos"]
    assert ("fotograma_jpeg" in datos) == (caso in ("S11", "S12"))
    if caso == "S12":
        assert [p["titulo"] for p in datos["pasos"]].count("WhatsApp no disponible") == 2
        assert datos["pasos"][-2]["vista"] == "registro"
    assert datos["pasos"][-1]["vista"] == ("modelo" if caso == "S13" else "recuperacion")


def test_frame_negro_llega_a_percepcion(cliente, monkeypatch):
    marcas = []

    def detectar(frame):
        marcas.append(frame.shape)
        assert not frame.any()
        return []

    monkeypatch.setattr(agente, "Percepcion", lambda **_: SimpleNamespace(detectar=detectar))
    datos = cliente.post("/laboratorio/robustez/S9").json
    assert datos["ok"]
    assert datos["fotograma_jpeg"]
    assert [paso["vista"] for paso in datos["pasos"]] == ["fotograma"] * 4 + ["recuperacion"]
    assert marcas == [(480, 640, 3)] * 5
    assert cliente.post("/laboratorio/robustez/S0").status_code == 404


def test_descarga_pdf(cliente):
    respuesta = cliente.get("/badges/plantilla")
    assert respuesta.status_code == 200
    assert respuesta.mimetype == "application/pdf"
    assert "attachment" in respuesta.headers["Content-Disposition"]
    assert respuesta.data.startswith(b"%PDF-")


def test_compara_alertas_dentro_y_fuera_del_cooldown(cliente):
    respuesta = cliente.post("/laboratorio/cooldown")
    assert respuesta.status_code == 200
    assert [(r["caso"], r["alertas"], r["ok"]) for r in respuesta.json["resultados"]] == [
        ("S6", 1, True), ("S7", 2, True),
    ]
