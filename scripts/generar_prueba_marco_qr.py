"""Genera una hoja A4 de prueba para BDG-007 y BDG-008, sin sobrescribir."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.generar_qr_badges import (  # noqa: E402
    CARD_H, CARD_W, DPI, EMPLEADOS_CSV, SHEET_H, SHEET_W,
    _fuente, hacer_tarjeta, leer_empleados,
)


def main():
    salida = Path("badges") / "prueba_marco_oscuro"
    rutas = [salida / "credenciales_007_008.png",
             salida / "credenciales_007_008.pdf"]
    if any(r.exists() for r in rutas) and "--reemplazar" not in sys.argv[1:]:
        raise FileExistsError("La hoja de prueba ya existe; no se sobrescribirá.")
    empleados = {e["badge"]: e for e in leer_empleados(EMPLEADOS_CSV)}
    ids = ("BDG-007", "BDG-008")
    if any(bid not in empleados for bid in ids):
        raise ValueError("Falta alguna de las credenciales solicitadas.")

    tarjetas = []
    for bid in ids:
        tarjeta, _ = hacer_tarjeta(empleados[bid])
        # Se conserva intacto el QR negro y su zona blanca de cuatro módulos.
        # El marco oscuro rodea esa zona sin invadirla.
        qr_x = (CARD_W - 400) // 2
        qr_y = int(CARD_H * 0.18) + int(CARD_H * 0.06)
        draw = ImageDraw.Draw(tarjeta)
        draw.rectangle((qr_x - 16, qr_y - 16, qr_x + 415, qr_y + 415),
                       outline=(15, 18, 18), width=16)
        # La versión original tiene muy poco espacio entre el QR y la banda.
        # Redibujar el identificador evita que el nuevo marco lo tape.
        y_estado = CARD_H - int(CARD_H * 0.12)
        draw.rectangle((0, qr_y + 416, CARD_W, y_estado - 1), fill="white")
        draw.text((CARD_W // 2, (qr_y + 416 + y_estado) // 2),
                  empleados[bid]["id_empleado"], fill=(20, 20, 20),
                  font=_fuente(26, negrita=True), anchor="mm")
        tarjetas.append(tarjeta)

    hoja = Image.new("RGB", (SHEET_W, SHEET_H), "white")
    espacio = 70
    x = (SHEET_W - 2 * CARD_W - espacio) // 2
    y = 160
    for tarjeta in tarjetas:
        hoja.paste(tarjeta, (x, y))
        x += CARD_W + espacio
    salida.mkdir(parents=True, exist_ok=True)
    hoja.save(rutas[0], dpi=(DPI, DPI))
    hoja.save(rutas[1], "PDF", resolution=DPI)
    print(f"Hoja creada: {rutas[0]} y {rutas[1]}")


if __name__ == "__main__":
    main()
