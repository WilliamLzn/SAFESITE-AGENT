"""Construye y publica el panel de demostración, privado por defecto."""
import argparse
from pathlib import Path
import os
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4


RAIZ = Path(__file__).resolve().parents[1]
SERVICIO = "safesite-panel-pruebas"
PAQUETE = ("__init__", "actuarios", "agente", "asistencia", "atribucion",
           "badge_reader", "config", "laboratorio", "memoria", "panel",
            "panel_nube", "percepcion", "razonamiento", "simulacion")
ARCHIVOS = {
    "deploy/Dockerfile.panel": "Dockerfile",
    "deploy/requirements-panel.txt": "deploy/requirements-panel.txt",
    "src/nomina/reglas.py": "src/nomina/reglas.py",
    "src/safesite/static/camara_web.js": "src/safesite/static/camara_web.js",
    **{p.relative_to(RAIZ).as_posix(): p.relative_to(RAIZ).as_posix()
       for p in (RAIZ / "src/safesite/muestras_test").glob("*.jpg")
       if re.fullmatch(r"[0-9a-f]{32}\.jpg", p.name)},
    **{f"src/safesite/{nombre}.py": f"src/safesite/{nombre}.py" for nombre in PAQUETE},
    **{f"badges/badge_BDG-{n}.png": f"badges/badge_BDG-{n}.png" for n in ("007", "008")},
    "runs/safesite/tuned_v2_s/weights/best.pt": "runs/safesite/tuned_v2_s/weights/best.pt",
}


def preparar_contexto(carpeta):
    if not any(destino.startswith("src/safesite/muestras_test/") for destino in ARCHIVOS.values()):
        raise ValueError("Faltan las fotos de test del simulador")
    for origen, destino in ARCHIVOS.items():
        fuente = RAIZ / origen
        salida = carpeta / destino
        if fuente.resolve() != fuente or not fuente.is_file():
            raise ValueError(f"Falta un archivo local ordinario en el contexto: {origen}")
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fuente, salida)


def gcloud(*args):
    prefijo = ["cmd.exe", "/d", "/c", "gcloud.cmd"] if os.name == "nt" else ["gcloud"]
    subprocess.run([*prefijo, *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--region", default="us-central1")
    parser.add_argument("--service-account", help="identidad de ejecución sin roles de proyecto")
    parser.add_argument("--publicar", action="store_true", help="construye y despliega; sin esta opción no cambia GCP")
    parser.add_argument("--demo-publica", action="store_true",
                        help="mantiene pública la demo sin nómina ni WhatsApp real")
    argumentos = parser.parse_args()
    for valor in (argumentos.project, argumentos.region):
        if not re.fullmatch(r"[a-z][a-z0-9-]+", valor):
            parser.error("Proyecto o región inválidos")
    if argumentos.publicar and not re.fullmatch(
            r"[a-z][a-z0-9-]+@" + re.escape(argumentos.project) + r"\.iam\.gserviceaccount\.com",
            argumentos.service_account or ""):
        parser.error("--publicar requiere una cuenta de ejecución del proyecto, sin roles de proyecto")
    with TemporaryDirectory(prefix="safesite-panel-build-") as carpeta:
        preparar_contexto(Path(carpeta))
        print(f"Contexto validado: {len(ARCHIVOS)} archivos, con fotos de test; sin .env, nómina ni historial.", flush=True)
        if not argumentos.publicar:
            return
        imagen = (f"{argumentos.region}-docker.pkg.dev/{argumentos.project}/safesite/"
                  f"{SERVICIO}:{uuid4().hex[:12]}")
        proyecto = f"--project={argumentos.project}"
        region = f"--region={argumentos.region}"
        gcloud("builds", "submit", carpeta, "--tag", imagen, proyecto, "--quiet")
        gcloud("run", "deploy", SERVICIO, "--image", imagen, proyecto, region,
               "--allow-unauthenticated" if argumentos.demo_publica else "--no-allow-unauthenticated",
               "--invoker-iam-check",
               "--service-account", argumentos.service_account,
               "--cpu=2", "--memory=2Gi", "--min-instances=0", "--max-instances=1",
               "--concurrency=6", "--timeout=120", "--cpu-boost", "--quiet")


if __name__ == "__main__":
    main()
