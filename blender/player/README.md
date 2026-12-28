# Player en Blender

- `player.blend`: modelo, rig FK y 30 acciones. Colecciones `Personaje`, `Normal` (botas + manos) y `Boxeador` (zapatillas + guantes; oculta por defecto). Mostrar solo una de las dos ultimas.
- `renders/<accion>/NN.png`: cuadros 256x256 transparentes. La camara replica el origen de los sprites (128, 236); 100 px = 1 unidad.
- `src/`: scripts que generan todo. Poses en `anims.py` y `combat_anims.py` (roll, block, parry, ataques 1 a 3), arma/estelas/chispa en `weapon.py`, cuerpo/gorro/capa/pantalon en `model.py`, `hands.py`, `shoes.py`, acabado de dibujo en `ink.py`, colores en `materials.py`.

Desde esta carpeta:

    blender -b --factory-startup -P src/build.py              # regenera player.blend (PISA cambios hechos a mano)
    blender -b player.blend -P src/render.py -- renders idle  # sin nombres: renderiza todas

Para usarlo como modelo 3D (GLB con las 30 acciones y `palette.json`), sin tocar `player.blend`:

    blender -b player.blend -P src/export_3d.py -- <carpeta>

Un cuadro de Blender = un cuadro de sprite. Cada accion guarda `fps_juego` como propiedad.

La capa se simula como tela en `cape_sim.py` (peso, viento, inercia, choque con el cuerpo); el aire de cada animacion se ajusta en `winds.py`. La carrera esta en `run_anim.py`; el derrape y la frenada, en `turn_anims.py`. Salto, caida, aterrizaje, pared y dash estan en `move_anims.py`; los ataques aereos, en `air_anims.py`.

El arma y los efectos aparecen solos segun las propiedades animadas del rig `arma` y `efecto`.

Combate, a 2 steps por cuadro: `attack_1` 10 cuadros (20 steps), `attack_2` 11 cuadros (22 steps), `attack_3` 14 (28), `roll` 9 (18).
`block_start` (2 cuadros) entra a `block_loop` (4, en bucle); `parry` son 6 cuadros a 20 fps.
