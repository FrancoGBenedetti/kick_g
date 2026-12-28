# Dibujar a mano las texturas

Cuatro hojas A4 (3508x2480 px). En `ejemplos/` esta como se ve hoy; en `plantillas/`, la misma hoja en celeste para dibujar encima.

| Hoja | Que cubre |
|---|---|
| `1_muros` | 6 piedras largas y 5 cortas, repartidas por todos los muros (2D y 3D) |
| `2_piso` | 6 losas vistas desde arriba |
| `3_personaje` | frente y espalda; la capa va aparte |
| `4_capa` | por fuera y por dentro |

## Como dibujar

- Papel: imprimir `plantillas/para_imprimir.pdf` en A4 horizontal. Tablet: abrir el PNG de `plantillas/` y dibujar en una capa encima.
- No tapar ni recortar los cuatro cuadrados negros: con ellos se endereza la foto.
- Lineas de 1 mm o mas (12 px en digital). Mas finas desaparecen en el juego.
- Piedras y losas: pintar el rectangulo completo, con su borde de tinta incluido.
- Personaje y capa: no mover hombros, cintura, rodillas ni ojos; pasarse un poco del contorno. El contorno negro de afuera lo pone el modelo.
- Sin sombras grandes ni luz de un lado: la luz la pone el juego. Grietas, manchas, pliegues y achurado si.
- El pantalon, las botas y la piel van con su color final.

## Como entregar

PNG, o foto/escaneo con la hoja entera, luz pareja y sin sombra de la mano. Guardar en `dibujos/` con el nombre de la hoja (`1_muros.png` o `.jpg`).

## Scripts

`medidas.json` tiene la posicion de cada pieza. Desde esta carpeta:

```bash
uv run --no-project --with opencv-python-headless --with numpy python src/recortar.py 1_muros dibujos/1_muros.jpg piezas
blender -b ../player/player.blend -P src/vistas.py -- prueba piezas idle 2 run_loop 4
```

`src/hojas.py` rehace las hojas a partir de `src/vistas.py` y `../../godot/tools/stone_sheet.gd`.
El juego todavia no lee `piezas/`: se conecta cuando haya dibujos definitivos.
