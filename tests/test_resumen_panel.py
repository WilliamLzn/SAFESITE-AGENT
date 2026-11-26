"""Resumen de asistencia con archivo temporal, sin datos reales."""
import json
from threading import Lock
from datetime import datetime

from src.safesite import asistencia


def test_resumen_panel_cuenta_entradas_y_no_confunde_visibilidad(tmp_path, monkeypatch):
    archivo = tmp_path / "marcaciones.jsonl"
    hoy = datetime.now().strftime("%Y-%m-%d")
    eventos = [
        {"badge": "A", "tipo": "entrada", "fecha": hoy, "hora": "08:00:00"},
        {"badge": "B", "tipo": "entrada", "fecha": hoy, "hora": "08:10:00"},
        {"badge": "B", "tipo": "salida", "fecha": hoy, "hora": "09:00:00"},
        {"badge": "A", "tipo": "entrada", "fecha": "2000-01-01", "hora": "08:00:00"},
    ]
    archivo.write_text("".join(json.dumps(e) + "\n" for e in eventos), encoding="utf-8")
    monkeypatch.setattr(asistencia, "ARCHIVO_MARCACIONES", archivo)
    registro = object.__new__(asistencia.RegistroAsistencia)
    registro.lock = Lock()
    registro._estado_actual = {"A": {"dentro": True}, "B": {"dentro": False}}
    registro._datos_nomina = {"empleados": {"A": {"nombre": "Ana"}}}
    resumen = registro.resumen_panel()
    assert resumen["dentro"] == 1
    assert resumen["entradas_hoy"] == 2
    assert resumen["eventos"][0]["tipo"] == "salida"
    assert resumen["eventos"][-1]["nombre"] == "Ana"
