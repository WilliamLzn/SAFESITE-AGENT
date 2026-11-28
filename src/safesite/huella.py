"""Medición optativa y trazable de energía y emisiones con CodeCarbon."""
import csv
import json
import math
import platform
import sys
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path


class MuestraRecursos:
    """Muestreo aproximado: CPU máquina, RSS del proceso y GPU del equipo."""
    def __init__(self):
        self.fin = threading.Event()
        self.valores = []
        self.hilo = threading.Thread(target=self._muestrear, daemon=True)

    def _muestrear(self):
        try:
            import psutil
            proceso = psutil.Process()
            psutil.cpu_percent(None)
            try:
                import pynvml
                pynvml.nvmlInit()
                gpu = pynvml.nvmlDeviceGetHandleByIndex(0)
            except Exception:
                gpu = None
            while not self.fin.wait(1):
                fila = {"cpu_maquina_porcentaje": psutil.cpu_percent(None),
                        "ram_proceso_mb": proceso.memory_info().rss / (1024 * 1024)}
                if gpu is not None:
                    try:
                        fila["gpu_porcentaje"] = pynvml.nvmlDeviceGetUtilizationRates(gpu).gpu
                        fila["vram_gpu_mb"] = pynvml.nvmlDeviceGetMemoryInfo(gpu).used / (1024 * 1024)
                    except Exception:
                        pass
                self.valores.append(fila)
        except Exception:
            # No convertir un fallo de telemetría en fallo del entrenamiento.
            return

    def iniciar(self):
        self.hilo.start()

    def detener(self):
        self.fin.set()
        self.hilo.join()
        claves = ("cpu_maquina_porcentaje", "ram_proceso_mb", "gpu_porcentaje", "vram_gpu_mb")
        resultado = {"intervalo_s": 1, "muestras": len(self.valores),
                     "gpu_indice_fisico": 0}
        for clave in claves:
            valores = [fila[clave] for fila in self.valores if clave in fila]
            resultado[f"{clave}_media"] = sum(valores) / len(valores) if valores else None
            resultado[f"{clave}_max"] = max(valores) if valores else None
        return resultado


def argumentos_huella(parser):
    parser.add_argument("--medir-huella", action="store_true",
                        help="activa CodeCarbon; requiere país, factor y fuente")
    parser.add_argument("--huella-pais", help="código ISO de tres letras del país")
    parser.add_argument("--huella-factor", type=float,
                        help="intensidad eléctrica en gCO2e/kWh")
    parser.add_argument("--huella-fuente", help="fuente y año del factor eléctrico")
    parser.add_argument("--huella-tarifa", type=float,
                        help="tarifa eléctrica por kWh (opcional)")
    parser.add_argument("--huella-moneda", help="moneda de la tarifa, por ejemplo COP")
    parser.add_argument("--huella-directorio", default="runs/huella",
                        help="directorio de resultados locales")


def validar_huella(args, parser):
    if not args.medir_huella:
        return
    if not args.huella_pais or len(args.huella_pais) != 3 or not args.huella_pais.isascii() or not args.huella_pais.isalpha():
        parser.error("--medir-huella requiere --huella-pais con código ISO de 3 letras")
    if args.huella_factor is None or not math.isfinite(args.huella_factor) or args.huella_factor <= 0 or not args.huella_fuente or not args.huella_fuente.strip():
        parser.error("--medir-huella requiere --huella-factor positivo y --huella-fuente")
    if args.huella_tarifa is not None and (not math.isfinite(args.huella_tarifa) or args.huella_tarifa < 0 or not args.huella_moneda or not args.huella_moneda.strip()):
        parser.error("--huella-tarifa requiere un valor no negativo y --huella-moneda")
    if args.huella_moneda and args.huella_tarifa is None:
        parser.error("--huella-moneda requiere --huella-tarifa")


def versiones():
    resultado = {"python": sys.version.split()[0], "sistema": platform.platform()}
    for paquete in ("codecarbon", "torch", "ultralytics", "numpy", "opencv-python"):
        try:
            resultado[paquete] = metadata.version(paquete)
        except metadata.PackageNotFoundError:
            resultado[paquete] = None
    return resultado


def crear_directorio(base, nombre):
    """Una carpeta única por ejecución; nunca sobrescribe evidencia previa."""
    ruta = Path(base) / f"{nombre}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid.uuid4().hex[:8]}"
    ruta.mkdir(parents=True, exist_ok=False)
    return ruta


@contextmanager
def medir_etapa(args, directorio, etapa, contexto=None):
    """Guarda CSV de CodeCarbon y metadatos, también ante errores del trabajo."""
    if not args.medir_huella:
        yield
        return
    try:
        from codecarbon import OfflineEmissionsTracker
    except ImportError as exc:
        raise RuntimeError("Instala CodeCarbon: pip install -r requirements-huella.txt") from exc
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    archivo_csv = f"{etapa}.csv"
    tracker = OfflineEmissionsTracker(
        country_iso_code=args.huella_pais.upper(),
        force_carbon_intensity_g_co2e_kwh=args.huella_factor,
        output_dir=str(directorio), output_file=archivo_csv,
        project_name=f"safesite_{etapa}", tracking_mode="machine",
        measure_power_secs=15, pue=1.0, save_to_file=True,
        save_to_api=False, log_level="info")
    tracker.start()
    recursos = MuestraRecursos()
    recursos.iniciar()
    inicio = time.perf_counter()
    fecha = datetime.now(timezone.utc).isoformat()
    estado = "completado"
    try:
        yield
    except BaseException:
        estado = "interrumpido_o_error"
        raise
    finally:
        duracion = time.perf_counter() - inicio
        resumen_recursos = recursos.detener()
        emisiones = tracker.stop()
        ruta_csv = directorio / archivo_csv
        fila = None
        if ruta_csv.exists():
            with ruta_csv.open(encoding="utf-8", newline="") as f:
                fila = next(csv.DictReader(f), None)
        energia = float(fila["energy_consumed"]) if fila and fila.get("energy_consumed") else None
        resumen = {
            "etapa": etapa, "estado": estado, "inicio_utc": fecha,
            "duracion_s": duracion, "pais_iso3": args.huella_pais.upper(),
            "factor_gco2e_kwh": args.huella_factor,
            "fuente_factor": args.huella_fuente, "pue": 1.0,
            "modo": "machine", "intervalo_s": 15,
            "energia_kwh": energia,
            "emisiones_kgco2e": emisiones,
            "emisiones_gco2e": emisiones * 1000 if emisiones is not None else None,
            "tarifa_por_kwh": args.huella_tarifa, "moneda": args.huella_moneda,
            "costo_electrico_estimado": energia * args.huella_tarifa if energia is not None and args.huella_tarifa is not None else None,
            "csv_codecarbon": archivo_csv if fila else None,
            "recursos_muestreados": resumen_recursos,
            "versiones": versiones(), "contexto": contexto or {},
        }
        with (directorio / f"{etapa}.json").open("w", encoding="utf-8") as f:
            json.dump(resumen, f, ensure_ascii=False, indent=2)
        if fila is None or energia is None or emisiones is None:
            print(f"ADVERTENCIA: medición incompleta en {etapa}; revisar logs de CodeCarbon.", file=sys.stderr)
