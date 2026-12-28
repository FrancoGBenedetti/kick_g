"""Textura de manchas sin costuras, hecha con ruido (nada descargado): charcos, musgo, grietas, nubes y fuego.

Uso: blender -b --factory-startup -P src/textures.py -- <godot>/assets/castle/tex
mancha.png guarda tres ruidos distintos en R, G y B.
"""
import os
import sys
import bpy
import numpy as np

N = 1024
rng = np.random.default_rng(5)


def norm(a):
    lo, hi = np.percentile(a, (.5, 99.5))
    return np.clip((a - lo) / (hi - lo), 0, 1)


def fractal(power=2.0, low=2):
    """Ruido por frecuencias: al ser periodico, la textura se repite sin costura."""
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing="ij")
    f = np.hypot(fx, fy)
    amp = np.where(f >= low, 1 / np.maximum(f, 1) ** power, 0)
    return norm(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) * amp).real)


def save(folder, name, *layers):
    data = np.stack([*layers, np.ones((N, N))], -1)
    image = bpy.data.images.new(name, N, N, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(data.astype(np.float32).ravel())
    image.filepath_raw = os.path.join(folder, name + ".png")
    image.file_format = "PNG"
    image.save()


def main(folder):
    os.makedirs(folder, exist_ok=True)
    save(folder, "mancha", fractal(2.4, 2), fractal(1.9, 2), fractal(1.5, 4))


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[sys.argv.index("--") + 1]))
