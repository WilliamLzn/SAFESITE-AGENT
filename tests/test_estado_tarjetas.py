"""Estado de tarjeta basado en evidencias y asistencia, sin cámara."""
from types import SimpleNamespace
import threading

from src.safesite import panel


def test_fusion_conserva_evidencia_hasta_que_haya_otra():
    previo = {"casco": True, "gafas": False}
    assert panel.fusionar_epp_escena(previo, {"casco": None, "gafas": True}) == {
        "casco": True, "gafas": True}
    assert previo == {"casco": True, "gafas": False}


def test_chaleco_solo_se_registra_si_fue_detectado():
    estado = panel.PanelSafeSite._estado_epp
    assert estado([SimpleNamespace(nombre="vest")])["chaleco"] is True
    assert estado([SimpleNamespace(nombre="helmet")])["chaleco"] is None


def test_badge_estado_consulta_asistencia():
    registro = SimpleNamespace(
        empleado_por_badge=lambda bid: {} if bid == "sin" else {"id_empleado": bid},
        esta_dentro=lambda bid: bid == "dentro",
    )
    instancia = object.__new__(panel.PanelSafeSite)
    instancia.registro = registro
    instancia.lock = threading.Lock()
    instancia.badges_activos = {
        bid: {"datos": {"badge_id": bid}, "ultima_deteccion": 0}
        for bid in ("dentro", "fuera", "sin")
    }
    estados = {d["badge_id"]: d["dentro"] for d in instancia.badge_estado()}
    assert estados == {"dentro": True, "fuera": False, "sin": None}
