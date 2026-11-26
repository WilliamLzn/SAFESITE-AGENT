"""Una credencial coincide con nómina sin afirmar identidad biométrica."""
from types import SimpleNamespace

from src.safesite.panel import credencial_registrada


class RegistroFalso:
    def empleado_por_badge(self, badge):
        return {"id_empleado": "EMP-001"} if badge == "BDG-001" else None


def test_credencial_requiere_badge_y_empleado_coincidentes():
    registro = RegistroFalso()
    assert credencial_registrada(SimpleNamespace(badge_id="BDG-001", id_empleado="EMP-001"), registro)
    assert not credencial_registrada(SimpleNamespace(badge_id="BDG-001", id_empleado="EMP-002"), registro)
    assert not credencial_registrada(SimpleNamespace(badge_id="BDG-999", id_empleado="EMP-001"), registro)
    assert not credencial_registrada(SimpleNamespace(badge_id="BDG-001", id_empleado=""), registro)
