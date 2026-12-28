"""Toma una hoja dibujada (foto, escaneo o PNG), la endereza con las marcas negras y saca las piezas.

uv run --no-project --with opencv-python-headless --with numpy python src/recortar.py <1_muros|2_piso|3_personaje|4_capa> <imagen> <carpeta>
"""
import json
import os
import sys
import cv2
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
M = json.load(open(os.path.join(HERE, "medidas.json")))
W, H = M["hoja"]


def corners(img):
    """Centro de las cuatro marcas: el cuadrado negro mas cercano a cada esquina."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, dark = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    h, w = gray.shape
    found = []
    for c in cv2.findContours(dark, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
        area = cv2.contourArea(c)
        (cx, cy), (a, b), _ = cv2.minAreaRect(c)
        if w * h * 2e-4 < area < w * h * 3e-3 and min(a, b) / max(a, b) > .7 and area > .85 * a * b:
            found.append((cx, cy))
    if len(found) < 4:
        sys.exit("No encuentro las cuatro marcas negras de las esquinas.")
    pick = [min(found, key=lambda p: np.hypot(p[0] - x, p[1] - y)) for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
    if len(set(pick)) < 4:
        sys.exit("Falta alguna marca de las esquinas.")
    return np.float32(pick)


def straighten(img):
    c = M["marca"]["margen"] + M["marca"]["lado"] / 2
    goal = np.float32([(c, c), (W - c, c), (W - c, H - c), (c, H - c)])
    page = cv2.warpPerspective(img, cv2.getPerspectiveTransform(corners(img), goal), (W, H), flags=cv2.INTER_CUBIC, borderValue=(255,) * 3)
    white = np.maximum(cv2.GaussianBlur(cv2.resize(page, (W // 8, H // 8)), (0, 0), 3)[4:14, 60:-60].reshape(-1, 3).max(0), 120)
    return np.clip(page * (255.0 / white), 0, 255).astype("uint8")   # el papel vuelve a ser blanco


def main(name, picture, out):
    os.makedirs(out, exist_ok=True)
    page = straighten(cv2.imread(picture))
    pieces = M["hojas"][name]["piezas"]
    if name[0] in "12":
        for kind, boxes in pieces.items():
            for i, (x, y, w, h) in enumerate(boxes):
                cut = page[y + 5:y + h - 5, x + 5:x + w - 5]
                cv2.imwrite(os.path.join(out, f"{kind}_{i}.png"), cv2.resize(cut, (1024, 512), interpolation=cv2.INTER_AREA))
        return
    order = ("frente", "espalda") if name[0] == "3" else ("dentro", "fuera")
    cuts = [page[y:y + h, x:x + w] for x, y, w, h in (pieces[k][0] for k in order)]
    cv2.imwrite(os.path.join(out, "personaje.png" if name[0] == "3" else "capa.png"), np.hstack(cuts))


main(*sys.argv[1:4])
