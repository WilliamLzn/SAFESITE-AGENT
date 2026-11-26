"""Comparación aislada de reglas reales con observaciones sintéticas."""
from types import SimpleNamespace

from .razonamiento import Razonamiento


def comparar_k(k):
    """Compara dos frames idénticos sin cámara, memoria ni actuadores."""
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= 10:
        raise ValueError("K debe ser un entero entre 1 y 10")

    def ejecutar(valor):
        razonamiento = Razonamiento(k_frames=valor)
        deteccion = SimpleNamespace(cls_id=3, conf=0.38)
        # La clase se obtiene de la configuración para evitar suposiciones de IDs.
        from . import config
        deteccion.cls_id = next(i for i, nombre in config.NOMBRES_CLASES.items()
                                if nombre == "no_helmet")
        frames = []
        for indice in range(2):
            incidentes = razonamiento.evaluar("simulacion", indice * 0.1,
                                               [deteccion])
            frames.append({"frame": indice + 1, "confirmado": bool(incidentes)})
        return {"k": valor, "frames": frames,
                "confirmado": any(f["confirmado"] for f in frames)}

    return {"base": ejecutar(2), "comparacion": ejecutar(k),
            "escenario": "Dos fotogramas consecutivos con no_helmet (confianza 0,38), ya filtrados."}
