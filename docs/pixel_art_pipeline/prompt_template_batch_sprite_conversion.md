# Prompt template — conversión batch de referencias a spritesheet (Aseprite → GameMaker)

Plantilla reutilizable. Completar los campos de la sección **PARÁMETROS** y pegar el prompt completo en una nueva conversación cada vez que haya una carpeta nueva de referencias para convertir (correr, saltar, atacar, etc.). No cambiar el resto del texto salvo que el estándar del proyecto cambie.

---

## PARÁMETROS (completar antes de usar)

```
CARPETA_ORIGEN        = { ruta o link pCloud a la carpeta con las imágenes de referencia }
NOMBRE_ANIMACION       = { ej: spr_run_loop_alt }
ACCION                 = { ej: correr, saltar, atacar con espada, bloquear }
ORDEN_DE_FRAMES        = { ej: alfabético por nombre de archivo / el orden que indique el usuario }
FRAME_DURATION_MS      = { ej: 100 — dejar que el usuario lo confirme si no se sabe }
```

---

## PROMPT (copiar desde aquí)

Necesito que uses Aseprite para convertir **todas las imágenes de la carpeta `CARPETA_ORIGEN`** en un spritesheet de pixel art listo para importar en GameMaker como una animación nueva llamada **`NOMBRE_ANIMACION`**, siguiendo exactamente el estándar visual del proyecto actual.

### Contexto que debés tomar en cuenta

1. Revisá `sprites/spr_player_idle_master/` como referencia principal de: tamaño de canvas, origin, proporciones, altura visible, posición de los pies, y estilo visual.
2. Usá como fuente de verdad de color el documento **`docs/pixel_art_pipeline/player_idle_palette.md`** de este mismo proyecto (valores reales medidos por clustering, no a ojo — organizados por elemento: línea compartida + 2-3 tonos de relleno). No inventes colores nuevos si el elemento ya tiene una familia definida ahí.
3. Usá como fuente de verdad de **proporciones** el documento **`docs/pixel_art_pipeline/proportion_guide.md`** y los templates en `docs/pixel_art_pipeline/templates/` — tienen las líneas de cabeza/hombro/pecho/cadera/rodilla/pies medidas en píxeles reales (Y=60/100/138/160/198/236 sobre canvas 256×256). Esto existe específicamente porque las IAs reinterpretan proporciones (ejemplo real: un salto salió con la cabeza más grande) — alinear solo por la altura total del bbox NO alcanza, hay que verificar la altura de cabeza (≈40px, de Y=60 a Y=100) por separado.
4. **No es una copia exacta del dibujo de referencia.** Igual que el idle del proyecto, cada elemento debe quedar con colores PLANOS (no degradados): 2 a 3 tonos de relleno por elemento + la línea de contorno compartida. Elementos que comparten material (ej. cinturón y botas, ambos de cuero café) deben compartir exactamente los mismos tonos, como ya pasa en el idle.

### Instrucciones paso a paso

1. **Listar y ordenar** todas las imágenes dentro de `CARPETA_ORIGEN` (orden: `ORDEN_DE_FRAMES`). Si no accedés al origen (link roto, carpeta vacía, permisos), decímelo explícitamente y no sigas.
2. Para **cada imagen**, uno por uno, en el mismo orden:
   a. Crear un canvas nuevo en Aseprite de **256×256 px**, fondo transparente.
   b. Insertar la imagen de referencia como **capa "Reference"**, escalada para que la altura visible del personaje sea coherente con `spr_player_idle_master` (mismo criterio de escala/posición que ya usamos: pies alineados a la misma línea de suelo que el idle, cabeza y cuerpo en proporción consistente).
   c. Crear una capa nueva encima con el nombre del frame (`frame_01`, `frame_02`, ...) y traducir la silueta/pose a pixel art plano usando **exclusivamente** los tonos del documento de paleta — sin agregar, quitar o reinterpretar elementos de la pose, ropa o accesorios del dibujo original.
   d. No eliminar la capa "Reference" del `.aseprite` de trabajo de ese frame (queda como respaldo), pero **excluirla del export final** (ocultarla o borrarla solo en una copia usada para exportar).
3. **Unir todos los frames** en un único archivo `.aseprite` multi-frame, en el orden `ORDEN_DE_FRAMES`, y crear un tag/animación llamado `NOMBRE_ANIMACION` con duración `FRAME_DURATION_MS` por frame (si no se especifica, usar 100 ms como default y avisarlo).
4. **Exportar** el resultado como:
   - Spritesheet PNG (grid horizontal, un frame al lado del otro), fondo transparente.
   - Un JSON/metadata de posiciones de frame si Aseprite lo genera automáticamente (opcional, dejarlo si sale gratis).
5. Guardar también el `.aseprite` fuente multi-frame (con las capas "Reference" conservadas por frame) — no solo el PNG final.
6. **Verificación antes de entregar** (documentar qué se comprobó):
   - Todos los frames en 256×256, mismo origin relativo, pies en la misma línea de suelo entre frames (nada de "saltos" verticales de un frame a otro).
   - **Proporción de cabeza:** comparar cada frame contra `proportion_guide.md` — la distancia de cima de cabeza a hombro debe rondar los 40px al mismo criterio de escala usado para el resto del cuerpo. Si un frame trae la cabeza notablemente más grande/chica (típico de generación por IA), recortarla y reescalarla localmente antes de la cuantización de color, sin tocar el resto del cuerpo ya alineado.
   - Paleta de color usada = solo la del documento de referencia (o una familia nueva de 2-3 tonos si el elemento no existía, documentando esos tonos nuevos).
   - Mismo número de frames que imágenes en `CARPETA_ORIGEN`, en el orden correcto.
   - Fondo transparente real en todos los frames (si la fuente tiene fondo verde u otro color sólido, quitarlo por chroma-key antes de alinear/cuantizar).

### Restricciones (siempre)

- No hagas commit.
- No hagas push.
- No cambies de rama.
- No modifiques código del juego (salvo que sea estrictamente necesario para algo que vos mismo me pediste explícitamente, y avisándolo).
- No sobrescribas sprites ni archivos existentes del proyecto — el resultado va en una carpeta nueva.
- No integres automáticamente el recurso en GameMaker (`.yy`/`.yyp`) salvo que yo lo pida explícitamente — dejá el spritesheet listo y las instrucciones manuales de importación.

### Entregables que necesito al final

1. Qué imágenes de `CARPETA_ORIGEN` se usaron y en qué orden quedaron como frames.
2. Ruta del `.aseprite` fuente (multi-frame, con capas de referencia).
3. Ruta del spritesheet PNG final exportado.
4. Confirmación: 256×256 por frame, fondo transparente, mismo origin/línea de suelo que `spr_player_idle_master`.
5. Nombre final de la animación/tag: `NOMBRE_ANIMACION`.
6. Instrucciones manuales exactas para importar el spritesheet en GameMaker como sprite con esa animación (Origin, número de frames, frame speed).
7. Cualquier color nuevo que hayas tenido que definir porque el elemento no existía en `player_idle_palette.md` (con sus 2-3 tonos), para poder sumarlo al documento de paleta oficial.
8. Si corregiste la proporción de cabeza en algún frame, decir cuáles y por cuánto.

---

## Notas de mantenimiento de esta plantilla

- Si el estándar visual del proyecto cambia (nuevo canvas, nuevo origin, nueva paleta), actualizar primero `docs/pixel_art_pipeline/player_idle_palette.md` y luego este prompt seguirá funcionando sin cambios (apunta al documento, no repite los valores).
- Si aparece un personaje/objeto distinto al player con su propia paleta, duplicar `player_idle_palette.md` como `<personaje>_palette.md` y referenciar ese archivo en el prompt en su lugar.
