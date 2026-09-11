# Paleta oficial del player — extraída de `spr_player_idle_master`

**Revisión 2:** valores recalculados con clustering de color real (agrupé todos los píxeles del personaje por distancia de color y medí qué porcentaje ocupa cada grupo) en vez de muestreo manual punto por punto. Resultado: la paleta es **más plana** de lo que documenté la primera vez — 2 a 3 tonos de relleno por parte, no 4. Esto confirma lo que señalaste directamente.

Fuente: `sprites/spr_player_idle_master/` (frame actual del idle), 256×256, origin (128,236).

## Línea de contorno (compartida en todo el sprite)
| Uso | Hex | RGB | % del total de píxeles del personaje |
|---|---|---|---|
| Línea general | `#2C2829` | 44,40,41 | 16.1% |
| Línea extra-oscura (pupila del sombrero, detalles) | `#161213` | 22,18,19 | 4.8% |

## Piel — 2 tonos
| Tono | Hex | RGB | % |
|---|---|---|---|
| Base | `#B4ADAD` | 180,173,173 | 11.8% |
| Sombra | `#746D6B` | 116,109,107 | 7.6% |

## Ojos — 2 tonos
| Tono | Hex | RGB |
|---|---|---|
| Base | `#934540` | 147,69,64 |
| Sombra / pupila | `#380502` | 56,5,2 |

## Pantalón — 2 tonos
| Tono | Hex | RGB | % |
|---|---|---|---|
| Base | `#FBF9F7` | 251,249,247 | 17.8% |
| Sombra | `#D8C8C1` | 216,200,193 | 5.4% |

## Capa (morada) — 3 tonos
| Tono | Hex | RGB | % |
|---|---|---|---|
| Base / luz | `#6C4279` | 108,66,121 | 6.9% |
| Sombra | `#4C2951` | 76,41,81 | 9.7% |
| Sombra oscura (pliegues) | `#36173A` | 54,23,58 | 6.0% |

## Cinturón y botas (café) — 3 tonos, familia compartida
| Tono | Hex | RGB | % |
|---|---|---|---|
| Base | `#895129` | 137,81,41 | 6.9% |
| Sombra | `#5D3215` | 93,50,21 | 2.8% |
| Sombra oscura | `#371D0D` | 55,29,13 | 2.9% |

## Sombrero (negro)
Reutiliza la línea general (`#2C2829`) como color de relleno principal, con `#161213` para la pupila del ojo del sombrero y blanco puro (`#FFFFFF`) para la esclera.

## Familias adicionales definidas en tareas posteriores (no vienen del idle, pero ya están en uso)
Estas no existían en el idle porque son objetos/materiales que el idle no tiene. Quedan documentadas acá para no perder el criterio de color usado:

| Familia | Línea | Base | Sombra | Brillo | Usado en |
|---|---|---|---|---|---|
| Madera de arco | `#2A2725` | `#874A2D` | `#4C3516` | `#AD7B75` | `spr_arrow_attack` |
| Guante/zapatilla roja (boxeo) | `#3D0A0A` | `#D33120` | `#780000` | `#FC6F59` | `boxidle` |
| Metal de lanza/pica | `#2A2725` | `#858482` | `#454342` | `#C6C2C1` | `spr_player_air_down_attack_1` |

## Resumen para referencia rápida
```
LÍNEA:   #2C2829  #161213
PIEL:    #B4ADAD  #746D6B
OJOS:    #934540  #380502
PANTS:   #FBF9F7  #D8C8C1
CAPA:    #6C4279  #4C2951  #36173A
CAFÉ:    #895129  #5D3215  #371D0D
```

## Notas
- Estos valores van a moverse levemente cada vez que retoques el idle a mano (como estás haciendo ahora con el reescalado) — si cambia mucho el resultado visual, conviene volver a correr el clustering en vez de asumir que esta tabla sigue siendo exacta. El método está documentado en `proportion_guide.md` § "Paleta de color".
- Si un elemento nuevo no tiene equivalente acá (ej. una tela nueva, otro metal), crear su propia mini-familia de 2-3 tonos + reutilizar la línea general — no copiar paletas genéricas de otro proyecto.
