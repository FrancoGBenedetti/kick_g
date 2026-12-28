"""Arma las hojas A4 (300 ppp): ejemplos/ (como se ve hoy), plantillas/ (celeste, para dibujar encima) y para_imprimir.pdf.

uv run --no-project --with pillow --with numpy python src/hojas.py <carpeta con las vistas crudas>
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
M = json.load(open(os.path.join(HERE, "medidas.json")))
W, H = M["hoja"]
BLUE = (120, 190, 235)


def font(size):
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)


def page(title, note):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    a, s = M["marca"]["margen"], M["marca"]["lado"]
    for x in (a, W - a - s):
        for y in (a, H - a - s):
            d.rectangle((x, y, x + s - 1, y + s - 1), fill="black")
    d.text((W / 2, 85), title, font=font(54), fill=(60, 60, 60), anchor="mm")
    d.text((W / 2, 150), note, font=font(34), fill=(130, 130, 130), anchor="mm")
    return img, d


def tracing(raw):
    """Solo las lineas del dibujo de hoy, en celeste."""
    flat = Image.new("RGBA", raw.size, "white")
    flat.alpha_composite(raw)
    g = np.asarray(flat.convert("L").filter(ImageFilter.GaussianBlur(1.5)), float)
    edge = np.hypot(*np.gradient(g))
    k = np.clip((edge - 1.5) / 6, 0, 1)[..., None]
    return Image.fromarray((255 * (1 - k) + np.array(BLUE) * k).astype("uint8"))


def main(raw_dir):
    prints = []
    for name, sheet in M["hojas"].items():
        whole = name[0] in "12"
        source = Image.open(os.path.join(raw_dir, name + ".png")).convert("RGBA") if whole else None
        demo, dd = page(sheet["titulo"], "Asi se ve hoy. Es solo referencia.")
        blank, bd = page(sheet["titulo"], "Pinta cada rectangulo completo, hasta el borde." if whole
                         else "Dibuja encima de la guia celeste. Pasate un poco del contorno.")
        for kind, boxes in sheet["piezas"].items():
            for i, (x, y, w, h) in enumerate(boxes):
                raw = source.crop((x, y, x + w, y + h)) if whole else Image.open(os.path.join(raw_dir, kind + ".png")).convert("RGBA")
                demo.paste(raw, (x, y), raw)
                if whole:
                    bd.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=BLUE, width=3)
                else:
                    blank.paste(tracing(raw), (x, y))
                for d in (dd, bd):
                    d.text((x + w / 2, y - 26), f"{kind} {i + 1}" if whole else kind, font=font(32), fill=(130, 130, 130), anchor="mm")
        for folder, img in (("ejemplos", demo), ("plantillas", blank)):
            os.makedirs(os.path.join(HERE, folder), exist_ok=True)
            img.save(os.path.join(HERE, folder, name + ".png"), dpi=(300, 300), optimize=True)
        prints.append(blank)
    prints[0].save(os.path.join(HERE, "plantillas", "para_imprimir.pdf"), save_all=True, append_images=prints[1:], resolution=300)


main(sys.argv[1])
