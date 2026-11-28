"""Extrae 12 escenas con una persona del split oficial de test para la demo."""
from pathlib import Path
import random
import shutil


def main():
    raiz = Path(__file__).resolve().parents[1]
    dataset = raiz / "dataset_v2"
    candidatas = []
    for etiqueta in sorted((dataset / "labels/test").glob("*.txt")):
        clases = [fila.split()[0] for fila in etiqueta.read_text().splitlines() if fila.strip()]
        if clases.count("6") == 1:
            candidatas.append(dataset / "images/test" / (etiqueta.stem + ".jpg"))
    destino = raiz / "src/safesite/muestras_test"
    destino.mkdir(exist_ok=True)
    for foto in random.Random(42).sample(candidatas, 12):
        shutil.copyfile(foto, destino / foto.name)
    foto_inicial = dataset / "images/test/24b4a30ad55bcdfc14fac14d80fee657.jpg"
    shutil.copyfile(foto_inicial, destino / foto_inicial.name)


if __name__ == "__main__":
    main()
