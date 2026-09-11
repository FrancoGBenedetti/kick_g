# Guía de proporciones del personaje — pipeline anti-reinterpretación

Problema que resuelve este documento: cuando una IA (Kling u otra) genera una pose nueva del personaje, **reinterpreta las proporciones** (ejemplo real: el sprite de salto salió con la cabeza más grande que el resto del set). Este documento fija las proporciones reales del personaje como números concretos, medidos, para poder verificar y corregir cualquier imagen nueva contra ellos — en vez de confiar en que la IA las respete.

## Fuente de verdad: los templates de `gm_resources/kick/tem/`

Copiados también a `docs/pixel_art_pipeline/templates/` en este proyecto. Son guías de líneas de colores sobre un canvas transparente — **no dibujes sobre la línea, la línea ES la medida**.

Extraje las coordenadas reales de cada línea leyendo los píxeles de los PNG (no a ojo). Coinciden **exactamente** con las macros que ya existen en `scripts/scr_config/scr_config.gml` (`PLAYER_HEAD_TOP_Y`, `PLAYER_SHOULDER_Y`, etc.) — o sea que los templates y el código del juego ya estaban de acuerdo, ahora queda documentado en un solo lugar.

### Landmarks verticales (canvas 256×256, origin en Y=236)

| Línea (color) | Y absoluto (canvas) | Y relativo al origin | Macro en scr_config.gml |
|---|---|---|---|
| Cima de la cabeza (rojo) | 60 | −176 | `PLAYER_HEAD_TOP_Y` |
| Hombros (naranja) | 100 | −136 | `PLAYER_SHOULDER_Y` |
| Pecho / mano (amarillo) | 138 | −98 | `PLAYER_CHEST_Y` |
| Cadera (verde/cian según template) | 160 | −76 | `PLAYER_HIP_Y` |
| Rodilla (cian/verde) | 198 | −38 | `PLAYER_KNEE_Y` |
| Pies (magenta) | 236 | 0 | `PLAYER_FEET_Y` |

**Altura de cabeza esperada: 100 − 60 = 40 px** (de cima de cabeza a línea de hombros). Esta es la medida que falló en el sprite de salto — si la cabeza mide notablemente más de 40px en ese mismo rango de escala, está sobredimensionada.

### Landmarks horizontales

| Línea | X absoluto | Referencia |
|---|---|---|
| Borde izquierdo del cuerpo | 100 | `bbox_left` / `col_left` |
| Borde derecho del cuerpo | 156 | `bbox_right` / `col_right` |
| Centro (origin X) | 128 | `xorigin` |

### Variantes por pose

- `Template_RUN_256x256.png` agrega una línea extra en Y=96 (referencia de hombro inclinado propia de la corrida).
- `Template_DASH_256x256.png` agrega una línea extra en Y=164 (variante de cadera).
- `Template_Ataque_Espada_384x256.png` usa canvas 384×256 (ver [canvas_ataque_espada.md] si existe, o el análisis de la conversación sobre el canvas de espada) con líneas verticales adicionales en X=330/340 marcando el alcance del arma.
- `Template_Personaje_256x256_Guias.png` tiene un set de líneas **distinto** (Y=95,128,140,148,180,218,255) que NO coincide con las demás — parece una versión exploratoria/anterior. **No usar como referencia** hasta confirmar con vos cuál es la intención; por ahora la fuente de verdad es el set que coincide con `scr_config.gml` (IDLE/RUN/DASH/ATTACK).

## Cómo se usa esto en el pipeline

Hasta ahora, nuestro proceso (ver `prompt_template_batch_sprite_conversion.md`) alineaba cada imagen nueva por **una sola medida**: la altura total del bounding box del personaje. Eso corrige el tamaño general pero **no corrige proporciones internas** — si la IA dibujó la cabeza más grande, escalar el cuerpo entero mantiene la cabeza grande, solo cambia de tamaño junto con todo lo demás. Por eso el jump salió con la cabeza grande incluso después de nuestro ajuste.

### Corrección nueva: escalado por landmarks, no por bbox global

1. Alinear el personaje nuevo por el bbox general como ya hacíamos (pies en Y=236, ancho centrado en X=128).
2. **Medir la altura de cabeza real** en la imagen ya alineada: detectar dónde termina el pelo/cabeza y empieza el cuello/hombro (esto requiere revisión visual — no hay forma confiable de automatizarlo a ciegas para cualquier pose nueva).
3. Comparar contra los 40px esperados (cima de cabeza → hombro).
4. Si la cabeza mide más o menos de eso (con tolerancia ~15%, o sea fuera de 34-46px): recortar solo la región de la cabeza y reescalarla al tamaño correcto, recomponiendo sobre el cuerpo ya alineado — sin tocar el resto del cuerpo, que ya está bien escalado.

Este paso 4 es manual/semi-automático por ahora: lo hago yo revisando cada frame nuevo contra esta tabla antes de darlo por terminado, no es un script ciego. Si en el futuro querés automatizarlo del todo, la opción robusta es el rig por partes que discutimos (cabeza como pieza separada que nunca cambia de tamaño porque nunca se regenera).

## Paleta de color — corrección importante

Medí la paleta real del idle actual con un clustering de color (no a ojo) y **confirmo lo que dijiste: es más plana de lo que había documentado antes**. El documento `player_idle_palette.md` queda actualizado con estos valores reales — 2 a 3 tonos de relleno por parte, más una línea de contorno compartida:

| Parte | Tonos de relleno | Línea |
|---|---|---|
| Piel | 2 (base + sombra) | compartida |
| Ojos | 2 (base + sombra/pupila) | compartida |
| Pantalón | 2 (base + sombra) | compartida |
| Capa | 3 (base + sombra + sombra oscura) | compartida |
| Cinturón / botas (café) | 3 (base + sombra + sombra oscura) | compartida |
| Sombrero | comparte el tono de línea como base, + un negro extra-oscuro para la pupila | — |

(Valores hex exactos en `player_idle_palette.md`, ya actualizado.)
