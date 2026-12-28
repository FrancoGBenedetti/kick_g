# Castillo: entrada trasera abandonada

Etapa de prueba de `../../godot`, hecha con scripts: cada ladrillo es una pieza con su color, y los muros se rompen solos. Las piedras van dibujadas, como el personaje: tono plano y borde de tinta.

- `src/kit.py`: malla y medidas para la tinta. `masonry.py`: muros, torres, arcos, losas. `nature.py`: hiedra, pasto, arboles. `props.py`: escombros, barriles, carreta, rejas, banderas, antorchas, braseros, cadenas y columnas.
- `src/textures.py`: la unica textura (`mancha.png`, ruido propio): charcos, musgo, grietas, nubes y fuego.
- `src/yard_3d.py`: patio del modo 3D. `src/front_2d.py`: fachada por capas del modo 2D.

Las medidas de lo que se pisa calzan con las colisiones de `scenes/main_3d.tscn` y `scenes/main.tscn`: si se mueve algo, mover ambos. Lo mismo con los fuegos: el fierro esta aca y la llama en la escena (en 2D, tambien en `tools/bake_castle_2d.gd`).

Para regenerar, desde esta carpeta:

```bash
blender -b --factory-startup -P src/build.py -- ../../godot/assets/castle
godot --path ../../godot --script tools/bake_castle_2d.gd
godot --headless --path ../../godot --import
```

Solo si cambia `textures.py`: `blender -b --factory-startup -P src/textures.py -- ../../godot/assets/castle/tex`.

El primero acepta `patio` o `fachada` al final para hacer solo uno. El segundo convierte la fachada en los PNG del 2D.
