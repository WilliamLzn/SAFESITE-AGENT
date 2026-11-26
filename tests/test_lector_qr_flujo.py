"""Pruebas del lector QR sin webcam ni registro de asistencia."""
import logging
import threading

import cv2
import numpy as np
import qrcode
import pytest

from src.safesite.badge_reader import LectorBadgeQR
from src.safesite.panel import FiltroConsultasPeriodicas
from src.safesite import badge_reader


def test_cola_conserva_solo_ultimo_frame_seleccionado():
    lector = LectorBadgeQR(detectar_cada_n_frames=2)
    lector._iniciado = True  # probar la cola sin iniciar el hilo
    for valor in range(1, 7):
        lector.encolar_frame(np.full((2, 2, 3), valor, dtype=np.uint8))
    assert len(lector._cola_frames) == 1
    assert int(lector._cola_frames[0][0, 0, 0]) == 6


def test_lector_decodifica_credencial_sintetica():
    contenido = "SAFESITE|BDG-999|EMP-999|Ejemplo|operario|MANANA|activo"
    imagen = np.array(qrcode.make(contenido).convert("RGB"))
    imagen = cv2.cvtColor(imagen, cv2.COLOR_RGB2BGR)
    gris = LectorBadgeQR._preprocesar(imagen)[0]
    texto, puntos = LectorBadgeQR._intentar_decodificar(gris)
    assert texto == contenido
    badge = LectorBadgeQR._parsear_qr(texto, 0)
    assert badge.valido and badge.badge_id == "BDG-999"
    assert puntos is not None


def test_respaldo_opencv_si_no_hay_zxing(monkeypatch):
    monkeypatch.setattr(badge_reader, "zxingcpp", None)
    contenido = "SAFESITE|BDG-999|EMP-999|Ejemplo|operario|MANANA|activo"
    imagen = np.array(qrcode.make(contenido).convert("RGB"))
    texto, puntos = LectorBadgeQR._intentar_decodificar(imagen)
    assert texto == contenido
    assert puntos is not None


@pytest.mark.skipif(badge_reader.zxingcpp is None, reason="ZXing no instalado")
def test_decodifica_qr_denso_reducido_en_escena():
    contenido = "SAFESITE|BDG-999|EMP-999|Trabajador Ejemplo|operario|MANANA|activo"
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
    qr.add_data(contenido)
    qr.make(fit=True)
    imagen = np.array(qr.make_image().convert("RGB"))
    imagen = cv2.resize(imagen, (150, 150), interpolation=cv2.INTER_AREA)
    escena = np.full((720, 1280, 3), 180, dtype=np.uint8)
    escena[100:250, 200:350] = imagen
    escena = cv2.GaussianBlur(escena, (3, 3), 0.7)
    texto, puntos = LectorBadgeQR._intentar_decodificar(escena)
    assert texto == contenido
    caja = LectorBadgeQR._extraer_caja(puntos, 0, escena.shape)
    assert 200 <= caja[0] < caja[2] <= 350
    assert 100 <= caja[1] < caja[3] <= 250


def test_hilo_detecta_y_publica_una_observacion_sintetica(monkeypatch):
    contenido = "SAFESITE|BDG-999|EMP-999|Ejemplo|operario|MANANA|activo"
    imagen = cv2.cvtColor(np.array(qrcode.make(contenido).convert("RGB")),
                          cv2.COLOR_RGB2BGR)
    lector = LectorBadgeQR(detectar_cada_n_frames=1)
    detectado = threading.Event()
    decodificar = lector._intentar_decodificar

    def observar(frame):
        resultado = decodificar(frame)
        if resultado[0]:
            detectado.set()
        return resultado

    monkeypatch.setattr(lector, "_intentar_decodificar", observar)
    lector.iniciar()
    try:
        lector.encolar_frame(imagen)
        assert detectado.wait(15), "El lector no decodificó el QR sintético"
    finally:
        lector.detener()
    assert lector.obtener_observaciones()[0]["BDG-999"].valido
    assert lector.obtener_lecturas()[0].badge.badge_id == "BDG-999"


def test_solo_silencia_consultas_periodicas_exitosas():
    filtro = FiltroConsultasPeriodicas()
    def registro(mensaje):
        return logging.LogRecord("werkzeug", logging.INFO, "", 1, mensaje, (), None)
    assert not filtro.filter(registro('"GET /estado HTTP/1.1" 200 -'))
    assert not filtro.filter(registro('"GET /badge/resumen/A HTTP/1.1" 200 -'))
    assert filtro.filter(registro('"GET /estado HTTP/1.1" 500 -'))
    assert filtro.filter(registro('"POST /badge/marcar/A/entrada HTTP/1.1" 200 -'))
