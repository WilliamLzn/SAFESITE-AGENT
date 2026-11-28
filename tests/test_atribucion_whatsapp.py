"""Atribución conservadora y mensajes sin contactar WhatsApp."""
from types import SimpleNamespace

import numpy as np
import pytest

from src.safesite import config
from src.safesite.actuarios import ActuadorBase, ActuadorWhatsApp
from src.safesite.agente import SafeSiteAgent
from src.safesite.atribucion import asociar_credenciales
from src.safesite.badge_reader import LectorBadgeQR
from src.safesite.percepcion import Deteccion


def deteccion(clase, caja):
    return Deteccion(clase, config.NOMBRES_CLASES[clase], 0.95, caja)


@pytest.fixture
def escena(monkeypatch):
    texto = "SAFESITE|BDG-007|EMP-007|Nombre del QR|obra|MANANA|activo"
    puntos = [[[25, 25], [55, 25], [55, 55], [25, 55]]]
    monkeypatch.setattr(LectorBadgeQR, "_intentar_decodificar", lambda _: (texto, puntos))
    registro = SimpleNamespace(empleado_por_badge=lambda _: registro.empleado)
    registro.empleado = {"id_empleado": "EMP-007", "estado_badge": "activo", "nombre": "Ana Demo"}
    return np.zeros((200, 200, 3), np.uint8), registro


def test_asocia_solo_la_falta_dentro_y_usa_la_nomina(escena):
    frame, registro = escena
    persona = deteccion(6, [10, 10, 90, 150])
    faltas = [deteccion(9, [20, 60, 40, 90]), deteccion(7, [120, 60, 160, 90])]
    credenciales = asociar_credenciales(frame, [persona, *faltas], registro)
    assert set(credenciales) == {9}
    assert credenciales[9].nombre == "Ana Demo"
    assert credenciales[9].badge_id == "BDG-007"


@pytest.mark.parametrize("ambiguedad", ["dos_personas", "bloqueado", "otro_empleado",
                                        "dos_qr", "sin_qr", "qr_fuera"])
def test_evitar_atribucion_ambigua(escena, monkeypatch, ambiguedad):
    frame, registro = escena
    detecciones = [deteccion(6, [10, 10, 90, 150]), deteccion(9, [20, 60, 40, 90])]
    if ambiguedad == "dos_personas":
        detecciones.append(deteccion(6, [110, 10, 180, 190]))
    elif ambiguedad == "bloqueado":
        registro.empleado["estado_badge"] = "bloqueado"
    elif ambiguedad == "otro_empleado":
        registro.empleado["id_empleado"] = "EMP-008"
    else:
        texto, puntos = LectorBadgeQR._intentar_decodificar(frame)
        lecturas = {"dos_qr": ([texto, texto], puntos * 2), "sin_qr": (None, None),
                    "qr_fuera": (texto, [[[120, 20], [160, 20], [160, 60], [120, 60]]])}
        monkeypatch.setattr(LectorBadgeQR, "_intentar_decodificar", lambda _: lecturas[ambiguedad])
    assert asociar_credenciales(frame, detecciones, registro) == {}


def test_mismo_incidente_llega_al_actuador_y_al_historial(escena, tmp_path):
    frame, registro = escena
    detecciones = [deteccion(6, [10, 10, 90, 150]), deteccion(9, [20, 60, 40, 90]),
                   deteccion(7, [120, 60, 160, 90])]

    class Registro(ActuadorBase):
        def alertar_lote(self, incidentes, **_):
            self.texto = ActuadorWhatsApp._caption_lote(incidentes, incluir_foto=False)

    salida = Registro()
    agente = SafeSiteAgent(percepcion=SimpleNamespace(detectar=lambda _: detecciones),
                           actuadores=[salida], guardar_frames=False,
                           archivo_historial=str(tmp_path / "historial.jsonl"),
                           asociar_credencial=lambda f, ds: asociar_credenciales(f, ds, registro))
    for i in range(config.K_FRAMES_CONFIRMACION):
        agente.procesar_frame(frame, "obra", t_stamp=100 + i * 0.1)
    historial = {i["clase_id"]: i for i in agente.memoria.historial}
    assert historial[9]["credencial_observada"]["id_empleado"] == "EMP-007"
    assert "credencial_observada" not in historial[7]
    assert "Ana Demo · EMP-007 · BDG-007\nEPP: SIN GUANTES" in salida.texto
    assert "EPP: SIN CASCO\nSin credencial asociada" in salida.texto
    assert "Foto del momento" not in salida.texto


def test_badge_original_en_un_fotograma_sintetico():
    import cv2
    from pathlib import Path

    ruta = Path(__file__).resolve().parents[1] / "badges" / "badge_BDG-007.png"
    frame = cv2.imread(str(ruta))
    h, w = frame.shape[:2]
    registro = SimpleNamespace(empleado_por_badge=lambda _: {
        "id_empleado": "EMP-007", "estado_badge": "activo"})
    resultado = asociar_credenciales(
        frame, [deteccion(6, [0, 0, w, h]), deteccion(9, [10, 20, 80, 90])], registro)
    assert resultado[9].id_empleado == "EMP-007"
    assert not resultado[9].nombre  # no suple el nombre con lo que diga el QR
