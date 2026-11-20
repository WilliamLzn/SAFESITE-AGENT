"""Una marcación por presentación, sin cámara ni datos de asistencia."""
from types import SimpleNamespace

from src.safesite.panel import ControlPresentacionQR


def test_presentacion_continua_y_retirada():
    control = ControlPresentacionQR()
    badge = SimpleNamespace(badge_id="BDG-001")
    visible = {badge.badge_id: badge}

    assert control.observar(visible) == [badge]
    assert control.observar(visible) == []
    assert control.observar({}) == []
    assert control.observar(visible) == []  # una pérdida aislada no rearma
    assert control.observar({}) == []
    assert control.observar({}) == []
    assert control.observar(visible) == [badge]


def test_badges_se_rearman_independientemente():
    control = ControlPresentacionQR()
    a, b = SimpleNamespace(badge_id="A"), SimpleNamespace(badge_id="B")
    assert control.observar({"A": a, "B": b}) == [a, b]
    assert control.observar({"B": b}) == []
    assert control.observar({"B": b}) == []
    assert control.observar({"A": a, "B": b}) == [a]
