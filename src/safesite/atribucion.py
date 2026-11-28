"""Asociación conservadora de credenciales con evidencia de un solo fotograma."""
import time

from . import config
from .badge_reader import LectorBadgeQR
from .razonamiento import CredencialIncidente


def _cobertura(caja, persona):
    x1, y1, x2, y2 = caja
    px1, py1, px2, py2 = persona
    area = max(0, x2 - x1) * max(0, y2 - y1)
    if not area:
        return 0.0
    return (max(0, min(x2, px2) - max(x1, px1))
            * max(0, min(y2, py2) - max(y1, py1))) / area


def asociar_credenciales(frame, detecciones, registro):
    """Exige una sola persona y un solo QR registrado, ambos en ese frame."""
    personas = [d for d in detecciones if d.cls_id == 6]
    faltas = [d for d in detecciones if d.cls_id in config.CLASES_INCUMPLIMIENTO]
    if frame is None or len(personas) != 1 or not faltas:
        return {}
    persona = personas[0].caja
    try:
        texto, puntos = LectorBadgeQR._intentar_decodificar(frame)
        if not isinstance(texto, str) or not texto or puntos is None or len(puntos) != 1:
            return {}
        caja = LectorBadgeQR._extraer_caja(puntos, 0, frame.shape)
        h, w = frame.shape[:2]
        if caja == [0, 0, w, h] or _cobertura(caja, persona) < 0.80:
            return {}
        badge = LectorBadgeQR._parsear_qr(texto, time.time())
        if not badge.valido or badge.estado_badge != "activo":
            return {}
        empleado = registro.empleado_por_badge(badge.badge_id)
        if (not empleado or not badge.id_empleado
                or empleado.get("id_empleado") != badge.id_empleado
                or empleado.get("estado_badge") != "activo"):
            return {}
        credencial = CredencialIncidente(badge.badge_id, empleado["id_empleado"],
                                         empleado.get("nombre") or "")
        return {clase: credencial for clase in {d.cls_id for d in faltas}
                if all(_cobertura(d.caja, persona) >= 0.50
                       for d in faltas if d.cls_id == clase)}
    except Exception:
        # Si no se puede vincular el QR, no se pierde la alerta de escena.
        return {}
