# Kick G: prueba del player en Godot

Sala de prueba (Godot 4.7) para el personaje hecho en Blender en `../blender/player`.
Vive en el mismo repo que el juego de GameMaker, pero es un proyecto aparte: no comparten archivos.
Abrir `project.godot` y pulsar F5. Un menu deja elegir 2D o 3D; Esc vuelve al menu.

## Controles 2D

| Accion | Teclado | Control |
|---|---|---|
| Mover | Flechas | Stick / cruceta |
| Saltar (tambien en pared) | Espacio | B |
| Dash | Shift | RT |
| Salto dash (tambien desde la pared) | Espacio + Shift, en cualquier orden | B + RT |
| Roll | A | A |
| Combo de lanza, en suelo o aire | Z Z Z | Y |
| Estocada hacia abajo, rebota en enemigos | Abajo + Z en el aire (mantener) | Stick abajo + Y |
| Block / parry | C | LB |
| Jab y recto / gancho | B / X | Cruceta abajo / X |

R reinicia. F2 cambia cuando nace la hitbox (primer step o sincronizada con el dibujo), F3 muestra cajas, F4 camara lenta.

## Controles 3D

| Accion | Teclado y mouse | Control |
|---|---|---|
| Mover (relativo a la camara) | WASD o flechas | Stick izquierdo |
| Camara | Mouse; sin tocarla, acompana sola | Stick derecho |
| Saltar, dash, salto dash | Igual que en 2D | Igual que en 2D |
| Roll | Q | A |
| Combo de lanza, en suelo o aire | Clic izquierdo o Z | Y |
| Estocada hacia abajo (la flecha amarilla marca a quien le cae) | E en el aire | RB |
| Encadenar rebotes | Mantener E, o E en cada caida | Mantener RB |
| Gancho | X | X |
| Block / parry | Clic derecho o C | LB |
| Jab y recto | F o B | Cruceta abajo |

R reinicia, F4 camara lenta.

## Codigo 3D

- `scripts/3d/`: `player_3d.gd` y `player_combat_3d.gd` usan las constantes del 2D (100 px = 1 m); el alcance de los golpes esta en `REACH`. `down_thrust_3d.gd` es la estocada: cuando sale, como busca al enemigo y los rebotes. `player_visual_3d.gd` anima el modelo y funde las poses. `follow_camera_3d.gd` es la camara.
- `shaders/toon.gdshader`: tonos planos de los sprites; la tinta viene en el modelo. `scenes/main_3d.tscn`: patio trasero del castillo.
- El golpe 3D siempre espera al dibujo (lo que en 2D hace F2).
- Para actualizar el modelo, desde `blender/player`: `blender -b player.blend -P src/export_3d.py -- ../../godot/assets/player_3d`.

## Castillo

- La etapa es la entrada trasera de un castillo abandonado, modelada en `../blender/castle` (ahi esta como regenerarla).
- El dibujo va aparte de la colision: los bloques de `Level` tienen `shown` apagado y solo chocan. Para verlos, prender `shown`.
- 3D: `assets/castle/patio.glb` con `scripts/3d/castle_model.gd` y los shaders `castle`, `leaf`, `glow` y `sky`.
- 2D: capas PNG en `assets/castle/2d` (lejos, medio, fondo, juego, frente), horneadas de noche con `tools/bake_castle_2d.gd`.

## Noche de lluvia

El proyecto usa Forward+ (reflejos y niebla volumetrica no existen en Compatibility). Piedras y personaje van dibujados; lo realista es la luz.

| Efecto | 3D | 2D |
|---|---|---|
| Piso mojado | charcos de `castle.gdshader` + SSR | `wet_floor_2d.gdshader` |
| Fuego y bloom | `fire_3d.gd`, `flame.gdshader`, glow del Environment | `fire_2d.gd`; la luz en los muros viene horneada |
| Niebla y rayos | niebla volumetrica del Environment, luna `Moon` | `air_2d.gdshader` |
| Lluvia | `rain_3d.gd` | `rain_2d.gd` |
| Color de los personajes | `mood_3d.gd` | `mood_2d.gd` |

Para mas o menos ambiente: `volumetric_fog_density`, `glow_intensity` y `adjustment_*` en el Environment de cada escena.

## Codigo 2D

- `scripts/player.gd`: movimiento. `player_combat.gd`: golpes, block y parry. `down_slash.gd`: estocada con rebote. `player_visual.gd`: animaciones. `dash_trail.gd`: estela del dash (valores de `afterimage_*`).
- Inercia al correr (2D y 3D): `TURN_*` en `player.gd`. Invertir la carrera derrapa 10 steps (`run_turn`) y soltar frena (`run_stop`). Saltar, dash, roll o atacar la cortan. No existe en el juego original: con `TURN_FROM` muy alto vuelve el giro instantaneo.
- `impact.gd`: micro pausa y temblor al golpear (`FREEZE` y `SHAKE`); el temblor usa la formula de `do_shake`.
- `hit_spark.gd`: particulas de impacto. `player_dust.gd`: cuando levantar polvo. `dust.gd`: dibujo de la nube. No existen en el juego original.
- Los valores salen de `obj_player` y `scr_config`, en px por step a 60 steps.
- Para actualizar los dibujos: copiar `../blender/player/renders/*` sobre `assets/player/`.
