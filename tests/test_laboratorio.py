"""Laboratorio sin cámara, archivos ni notificaciones reales."""
import pytest

from src.safesite import config
from src.safesite.laboratorio import comparar_k
from src.safesite.razonamiento import Razonamiento


def test_compara_la_regla_temporal_real_sin_cambiar_configuracion():
    original = config.K_FRAMES_CONFIRMACION
    resultado = comparar_k(3)
    assert resultado["base"]["confirmado"] is True
    assert resultado["comparacion"]["confirmado"] is False
    assert resultado["base"]["frames"][1]["confirmado"] is True
    assert config.K_FRAMES_CONFIRMACION == original
    assert Razonamiento().k_frames == original


def test_confirmacion_en_primer_frame():
    resultado = comparar_k(1)["comparacion"]
    assert resultado["frames"][0]["confirmado"] is True
    assert resultado["frames"][1]["confirmado"] is False


@pytest.mark.parametrize("valor", [None, True, 0, 11, 2.5, "3"])
def test_rechaza_k_invalido(valor):
    with pytest.raises(ValueError):
        comparar_k(valor)
