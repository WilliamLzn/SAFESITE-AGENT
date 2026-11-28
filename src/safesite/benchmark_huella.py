"""Benchmark local del ciclo del agente, sin cámara ni mensajes externos."""
import argparse
import hashlib
import json
import random
import statistics
import time
from pathlib import Path

from .huella import argumentos_huella, validar_huella, crear_directorio, medir_etapa


class ActuadorNulo:
    def alertar_lote(self, incidentes, frame_anotado=None):
        pass


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imagenes", required=True, help="carpeta local de imágenes")
    parser.add_argument("--modelo", required=True, help="checkpoint local")
    parser.add_argument("--device", default="cpu", help="cpu o índice GPU, p. ej. 0")
    parser.add_argument("--frames", type=int, default=1000)
    parser.add_argument("--calentamiento", type=int, default=10)
    parser.add_argument("--semilla", type=int, default=42)
    argumentos_huella(parser)
    args = parser.parse_args()
    validar_huella(args, parser)
    if not args.medir_huella:
        parser.error("el benchmark requiere --medir-huella y sus parámetros")
    if args.frames <= 0 or args.calentamiento < 0:
        parser.error("--frames debe ser positivo y --calentamiento no negativo")
    modelo = Path(args.modelo)
    carpeta = Path(args.imagenes)
    if not modelo.is_file() or not carpeta.is_dir():
        parser.error("el checkpoint y la carpeta de imágenes deben existir")
    rutas = sorted(p for p in carpeta.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not rutas:
        parser.error("la carpeta no contiene imágenes jpg/jpeg/png")
    random.Random(args.semilla).shuffle(rutas)

    import cv2
    from .agente import SafeSiteAgent

    imagenes = []
    for ruta in rutas:
        imagen = cv2.imread(str(ruta))
        if imagen is None:
            raise ValueError(f"No se puede leer la imagen: {ruta}")
        imagenes.append(imagen)
    salida = crear_directorio(args.huella_directorio, "benchmark")
    contexto = {
        "modelo": str(modelo.resolve()), "modelo_sha256": sha256(modelo),
        "imagenes_directorio": str(carpeta.resolve()),
        "imagenes": [{"nombre": p.name, "sha256": sha256(p)} for p in rutas],
        "semilla": args.semilla, "device": args.device,
        "frames_solicitados": args.frames, "calentamiento_frames": args.calentamiento,
        "perfil": "evaluacion", "actuador": "nulo", "imagenes_en_memoria": True,
        "incluye_carga_modelo_y_calentamiento": False,
    }
    agente = SafeSiteAgent(ruta_modelo=str(modelo), device=args.device,
                           actuadores=[ActuadorNulo()], guardar_frames=False)
    for i in range(args.calentamiento):
        agente.procesar_frame(imagenes[i % len(imagenes)], zona="benchmark")
    if agente.frames_fallidos:
        raise RuntimeError("Falló el calentamiento; revisar el modelo y dispositivo")
    agente.reset()
    with medir_etapa(args, salida, "inferencia_agente", contexto):
        inicio = time.perf_counter()
        for i in range(args.frames):
            agente.procesar_frame(imagenes[i % len(imagenes)], zona="benchmark")
        duracion = time.perf_counter() - inicio
    resumen = agente.resumen_ejecucion()
    n = resumen["frames_procesados"]
    resumen.update({
        "duracion_bucle_s": duracion,
        "fps_bucle": n / duracion if duracion else None,
        "latencia_mediana_ms": statistics.median(agente.latencias_ms) if n else None,
        "frames_solicitados": args.frames,
        "resultado_valido": n == args.frames and resumen["frames_fallidos"] == 0,
    })
    archivo = salida / "inferencia_agente.json"
    with archivo.open(encoding="utf-8") as f:
        datos = json.load(f)
    datos["rendimiento"] = resumen
    valido = (resumen["resultado_valido"] and datos["energia_kwh"] is not None
              and datos["emisiones_gco2e"] is not None)
    resumen["resultado_valido"] = valido
    for origen, destino in (("energia_kwh", "energia_kwh_por_1000_frames"),
                             ("emisiones_gco2e", "emisiones_gco2e_por_1000_frames")):
        datos[destino] = datos[origen] * 1000 / n if valido and datos[origen] is not None else None
    with archivo.open("w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(f"Resultado: {archivo}")
    if not valido:
        raise SystemExit("Benchmark inválido: frames fallidos o medición incompleta; no usar métricas normalizadas.")


if __name__ == "__main__":
    main()
