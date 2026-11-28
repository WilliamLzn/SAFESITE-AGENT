"""Pruebas de medición sin GPU, CodeCarbon, datos ni llamadas externas."""
import argparse
import csv
import json
import sys
import types

import pytest

from src.safesite.huella import argumentos_huella, validar_huella, medir_etapa


def opciones(*extra):
    parser = argparse.ArgumentParser()
    argumentos_huella(parser)
    args = parser.parse_args(list(extra))
    validar_huella(args, parser)
    return args


class TrackerFalso:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def start(self):
        pass

    def stop(self):
        with open(f"{self.kwargs['output_dir']}/{self.kwargs['output_file']}",
                  "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["energy_consumed"])
            w.writeheader()
            w.writerow({"energy_consumed": "0.5"})
        return 0.2


@pytest.fixture
def tracker_falso(monkeypatch):
    monkeypatch.setitem(sys.modules, "codecarbon",
                        types.SimpleNamespace(OfflineEmissionsTracker=TrackerFalso))


def test_validacion_exige_factor_y_fuente():
    with pytest.raises(SystemExit):
        opciones("--medir-huella", "--huella-pais", "COL")
    with pytest.raises(SystemExit):
        opciones("--medir-huella", "--huella-pais", "COL", "--huella-factor",
                 "nan", "--huella-fuente", "ejemplo")


def test_sin_medicion_no_necesita_codecarbon(tmp_path):
    with medir_etapa(opciones(), None, "entrenamiento"):
        pass
    assert list(tmp_path.iterdir()) == []


def test_guarda_metricas_y_costos(tmp_path, tracker_falso):
    args = opciones("--medir-huella", "--huella-pais", "COL", "--huella-factor",
                    "400", "--huella-fuente", "ejemplo", "--huella-tarifa",
                    "2", "--huella-moneda", "COP")
    with medir_etapa(args, tmp_path, "test", {"semilla": 42}):
        pass
    datos = json.loads((tmp_path / "test.json").read_text(encoding="utf-8"))
    assert datos["energia_kwh"] == 0.5
    assert datos["emisiones_gco2e"] == 200
    assert datos["costo_electrico_estimado"] == 1
    assert datos["contexto"]["semilla"] == 42


def test_guarda_estado_ante_error(tmp_path, tracker_falso):
    args = opciones("--medir-huella", "--huella-pais", "COL", "--huella-factor",
                    "400", "--huella-fuente", "ejemplo")
    with pytest.raises(ValueError):
        with medir_etapa(args, tmp_path, "test"):
            raise ValueError("fallo simulado")
    datos = json.loads((tmp_path / "test.json").read_text(encoding="utf-8"))
    assert datos["estado"] == "interrumpido_o_error"


def test_benchmark_sin_modelo_ni_servicios(tmp_path, tracker_falso, monkeypatch):
    import cv2
    import numpy as np
    from src.safesite import agente, benchmark_huella

    class AgenteFalso:
        def __init__(self, **kwargs):
            assert isinstance(kwargs["actuadores"][0], benchmark_huella.ActuadorNulo)
            self.reset()

        def reset(self):
            self.latencias_ms = []
            self.frames_fallidos = 0

        def procesar_frame(self, frame, zona):
            self.latencias_ms.append(10)

        def resumen_ejecucion(self):
            return {"frames_procesados": len(self.latencias_ms),
                    "frames_fallidos": self.frames_fallidos}

    monkeypatch.setattr(agente, "SafeSiteAgent", AgenteFalso)
    imagenes = tmp_path / "imagenes"
    imagenes.mkdir()
    assert cv2.imwrite(str(imagenes / "imagen.png"), np.zeros((10, 10, 3), dtype=np.uint8))
    modelo = tmp_path / "modelo.pt"
    modelo.write_bytes(b"modelo simulado")
    salida = tmp_path / "salida"
    monkeypatch.setattr(sys, "argv", [
        "benchmark", "--imagenes", str(imagenes), "--modelo", str(modelo),
        "--frames", "5", "--calentamiento", "1", "--medir-huella",
        "--huella-pais", "COL", "--huella-factor", "400",
        "--huella-fuente", "ejemplo", "--huella-directorio", str(salida)])
    benchmark_huella.main()
    archivo = next(salida.glob("*/inferencia_agente.json"))
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos["rendimiento"]["resultado_valido"]
    assert datos["energia_kwh_por_1000_frames"] == 100
    assert datos["contexto"]["semilla"] == 42
