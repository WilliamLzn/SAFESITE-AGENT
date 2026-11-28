"""Publica un panel operativo privado y un webhook WhatsApp firmado."""
import argparse
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import sleep
from uuid import uuid4

from cloudrun_panel import ARCHIVOS, RAIZ


PROJECT = "safesite-512105"
REGION = "us-central1"
PANEL = "safesite-operativo"
WEBHOOK = "safesite-webhook"
DB = "safesite-whatsapp"
QUEUE = "safesite-whatsapp"
CANAL = ("WHATSAPP_TOKEN", "WHATSAPP_PHONE_ID", "WHATSAPP_DESTINATARIO")
META = (*CANAL, "WHATSAPP_APP_SECRET", "WEBHOOK_VERIFY_TOKEN")


def cli(*args, entrada=None, consultar=False, strict=True):
    prefijo = ["cmd.exe", "/d", "/c", "gcloud.cmd"] if os.name == "nt" else ["gcloud"]
    r = subprocess.run([*prefijo, *args, f"--project={PROJECT}", "--quiet"],
                       input=entrada, capture_output=consultar, check=False)
    if r.returncode and strict:
        raise RuntimeError("gcloud falló: " + " ".join(args[:4]))
    return r


def nombre_secreto(variable):
    return "safesite-nube-" + variable.lower().replace("_", "-")


def copiar_contexto(carpeta):
    archivos = {origen: destino for origen, destino in ARCHIVOS.items() if destino.startswith("src/")}
    archivos.update({"deploy/Dockerfile.whatsapp": "Dockerfile",
                     "deploy/requirements-whatsapp.txt": "deploy/requirements-whatsapp.txt",
                     "src/safesite/webhook_whatsapp.py": "src/safesite/webhook_whatsapp.py",
                     "src/safesite/whatsapp_nube.py": "src/safesite/whatsapp_nube.py"})
    for origen, destino in archivos.items():
        fuente, salida = RAIZ / origen, Path(carpeta) / destino
        if fuente.resolve() != fuente or not fuente.is_file():
            raise ValueError(f"Archivo inesperado en el contexto: {origen}")
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fuente, salida)
    print(f"Contexto validado: {len(archivos)} archivos de código y configuración; sin credenciales.", flush=True)


def existe(*args):
    return cli(*args, consultar=True, strict=False).returncode == 0


def identidad(nombre):
    return f"{nombre}@{PROJECT}.iam.gserviceaccount.com"


def conceder_firestore(cuenta):
    argumentos = ("projects", "add-iam-policy-binding", PROJECT,
                  f"--member=serviceAccount:{cuenta}", "--role=roles/datastore.user",
                  "--condition=title=safesite-nube-db,expression="
                  f"resource.name == 'projects/{PROJECT}/databases/{DB}'")
    for demora in (3, 6, 12, 0):
        resultado = cli(*argumentos, consultar=True, strict=False)
        if resultado.returncode == 0:
            return
        error = resultado.stderr.decode(errors="replace")
        if not demora or "does not exist" not in error:
            raise RuntimeError(error.strip() or "No se pudo asignar el acceso a Firestore")
        print("IAM aún no reconoce la cuenta recién creada; reintentando.", flush=True)
        sleep(demora)


def preparar_recursos():
    # Se cargan solo en el proceso de publicación; no entran al contexto.
    sys.path.insert(0, str(RAIZ))
    import src.safesite  # noqa: F401

    variables = {k: os.getenv(k) for k in META if k != "WEBHOOK_VERIFY_TOKEN"}
    faltantes = [k for k, v in variables.items() if not v]
    if faltantes:
        raise RuntimeError(f"Faltan credenciales locales: {', '.join(faltantes)}")
    if not variables["WHATSAPP_DESTINATARIO"].lstrip("+").isdigit():
        raise RuntimeError("El destinatario debe ser un número internacional.")
    variables["WHATSAPP_DESTINATARIO"] = variables["WHATSAPP_DESTINATARIO"].lstrip("+")
    variables["WEBHOOK_VERIFY_TOKEN"] = secrets.token_urlsafe(32)

    cli("services", "enable", "firestore.googleapis.com", "cloudtasks.googleapis.com",
        "secretmanager.googleapis.com")
    if not existe("firestore", "databases", "describe", f"--database={DB}"):
        cli("firestore", "databases", "create", f"--database={DB}",
            f"--location={REGION}", "--type=firestore-native")
    if not existe("tasks", "queues", "describe", QUEUE, f"--location={REGION}"):
        cli("tasks", "queues", "create", QUEUE, f"--location={REGION}",
            "--max-dispatches-per-second=1", "--max-concurrent-dispatches=1", "--max-attempts=4")
    for servicio, claves in ((PANEL, CANAL), (WEBHOOK, META)):
        cuenta = identidad(servicio)
        if not existe("iam", "service-accounts", "describe", cuenta):
            cli("iam", "service-accounts", "create", servicio)
        miembro = f"--member=serviceAccount:{cuenta}"
        conceder_firestore(cuenta)
        for clave in claves:
            nombre = nombre_secreto(clave)
            if not existe("secrets", "describe", nombre):
                cli("secrets", "create", nombre, "--replication-policy=automatic",
                    "--data-file=-", entrada=variables[clave].encode())
            cli("secrets", "add-iam-policy-binding", nombre, miembro,
                "--role=roles/secretmanager.secretAccessor")
    tarea = identidad(PANEL)
    miembro = f"--member=serviceAccount:{tarea}"
    cli("tasks", "queues", "add-iam-policy-binding", QUEUE, f"--location={REGION}",
        miembro, "--role=roles/cloudtasks.enqueuer")
    cli("iam", "service-accounts", "add-iam-policy-binding", tarea, miembro,
        "--role=roles/iam.serviceAccountUser")


def desplegar(imagen):
    numero = cli("projects", "describe", PROJECT, "--format=value(projectNumber)",
                 consultar=True).stdout.decode().strip()
    if not numero.isdigit():
        raise RuntimeError("No se pudo leer el número del proyecto")
    url_panel = f"https://{PANEL}-{numero}.{REGION}.run.app"
    compartir = f"SAFESITE_PROJECT={PROJECT},SAFESITE_FIRESTORE_DATABASE={DB}"
    cola = f"projects/{PROJECT}/locations/{REGION}/queues/{QUEUE}"
    for servicio, claves, app, memoria, acceso, extra in (
        (PANEL, CANAL, "crear_panel_operativo", "2Gi", "--no-allow-unauthenticated",
         f",SAFESITE_PANEL_URL={url_panel},SAFESITE_WHATSAPP_QUEUE={cola},"
         f"SAFESITE_TASKS_IDENTITY={identidad(PANEL)}"),
        (WEBHOOK, META, "crear_webhook_nube", "512Mi", "--allow-unauthenticated", ""),
    ):
        mapeo = ",".join(f"{k}={nombre_secreto(k)}:latest" for k in claves)
        cli("run", "deploy", servicio, f"--image={imagen}", f"--region={REGION}",
            acceso, "--invoker-iam-check", f"--service-account={identidad(servicio)}",
            f"--memory={memoria}", f"--cpu={'2' if servicio == PANEL else '1'}",
            "--min-instances=0", "--max-instances=1", "--concurrency=6", "--timeout=120",
            f"--set-env-vars={compartir},SAFESITE_APP=src.safesite.whatsapp_nube:{app}{extra}",
            f"--set-secrets={mapeo}")
        if servicio == PANEL:
            cli("run", "services", "add-iam-policy-binding", servicio, f"--region={REGION}",
                f"--member=serviceAccount:{identidad(PANEL)}", "--role=roles/run.invoker")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publicar", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="safesite-whatsapp-build-") as carpeta:
        copiar_contexto(carpeta)
        if not args.publicar:
            return
        preparar_recursos()
        imagen = f"{REGION}-docker.pkg.dev/{PROJECT}/safesite/safesite-whatsapp:{uuid4().hex[:12]}"
        cli("builds", "submit", carpeta, "--tag", imagen)
        desplegar(imagen)


if __name__ == "__main__":
    main()
