# Half-Life 64 v1.5.1: notas para adaptar sistemas a HLPS2

Referencia estudiada: https://github.com/ToxyCola/Half-Life-Nintendo-64-Port/tree/v1.5.1

Este documento registra una evaluación técnica. **No incorpora código, binarios ni datos de Valve** del port N64. La implementación de HLPS2 debe ser nativa para PS2 y conservar sus propios formatos y backend.

## Conclusión

Half-Life 64 es una referencia útil de arquitectura y algoritmos, pero no es una base compilable para PS2:

- Su render usa libdragon + tiny3d, RSP/RDP y formatos CI8/TMEM de Nintendo 64.
- Su salida de assets está preparada para el VR4300 big-endian y el runtime N64.
- HLPS2 necesita EE/GS, DMA, VU0/VU1 y un backend de entrada, audio y DVD propio.
- No se deben trasladar llamadas libdragon, tiny3d, RSPQ o estructuras de hardware N64 al ejecutable PS2.

## Sistemas que conviene estudiar y reimplementar

| Sistema del port N64 | Valor para HLPS2 | Adaptación necesaria |
|---|---|---|
| `tools/bsp2n64.py` + `src/bsp.c` | Muy alto | Mantener el análisis GoldSrc BSP v30, pero emitir un formato PS2 propio. Separar geometría, colisión, PVS, entidades y materiales. |
| `src/pmove.c` + `valve_sdk/pm_shared/` | Muy alto | Reutilizar conceptualmente el puente entre movimiento de Valve y trazas del motor; implementar trazas contra los hulls BSP de HLPS2. Revisar licencia antes de incorporar código SDK. |
| `tools/mdl2n64.py` + `src/studio.c` | Alto | Reimplementar lector de MDL v10, jerarquía ósea, secuencias y animación para el formato runtime PS2. No usar los bloques HLM1/N64. |
| `src/entities.c`, `src/npc.c`, `src/weapons.c` | Alto | Tomar como referencia el comportamiento de puertas, botones, triggers, NPC y armas; adaptar por etapas y medir CPU/RAM. |
| `src/sound.c` | Medio/alto | La arquitectura de canales, sonidos espaciales, loops y caché sirve como referencia. El mezclador y salida de audio deben ser PS2/IOP, no libdragon. |
| `src/render.c` | Conceptos solamente | Rehacer el render con GS + DMA/VU. No trasladar tiny3d, RDP, CI8/TMEM ni los buffers RSP. |

## Decisiones de arquitectura para PS2

1. **Formato intermedio propio:** crear conversores offline que lean BSP/MDL/WAD/SPR/VTF cuando corresponda y produzcan paquetes PS2 alineados, con tamaños y offsets validados.
2. **BSP primero:** empezar por cabecera, lumps, entidades, planos, nodos, leaves, faces y clipnodes. Después construir un mapa de prueba pequeño con colisión.
3. **Colisión separada del render:** la física y el movimiento deben poder probarse aunque el renderer todavía dibuje solamente geometría simple.
4. **Render nativo:** preparar listas de vértices/materiales en EE; transferir por DMA y usar VU1 para transformación/iluminación y GS para rasterizado. Medir ancho de banda y VRAM; no asumir que el pipeline N64 se puede traducir directamente.
5. **Memoria estricta:** PS2 dispone de 32 MB de RDRAM y 4 MB de eDRAM GS. Usar streaming por mapa, cachés con límite y carga bajo demanda de texturas/modelos/sonidos.
6. **I/O separado:** el lector DVD/USB/LAN debe entregar archivos mediante una interfaz común. No mezclar el cargador de recursos con el parser BSP.
7. **Sin dependencia de red externa:** LAN puede servir para desarrollo/transferencia, pero el juego debe funcionar desde disco o medio local.

## Ruta de implementación propuesta

- **Fase A — BSP PS2:** parser robusto de BSP GoldSrc v30 + validador de offsets/lumps + conversor a paquete PS2.
- **Fase B — mapa de prueba:** cargar un mapa mínimo, dibujar caras estáticas y mostrar entidades; luego colisión de jugador.
- **Fase C — movimiento:** conectar el movimiento tipo GoldSrc a las trazas BSP; probar caminar, salto, escaleras y agua.
- **Fase D — modelos:** parser MDL v10, malla estática primero, luego huesos y animaciones.
- **Fase E — gameplay:** entidades esenciales (worldspawn, func_door, func_button, trigger_once/multiple, changelevel), después armas y NPC.
- **Fase F — audio y contenido:** audio IOP, caché y streaming; ampliar mapas y assets gradualmente.

## Límites de esta evaluación

- El código de Half-Life 64 está escrito para Nintendo 64 y requiere su toolchain; no es un backend PS2.
- La existencia de `pm_shared.c` en el árbol de referencia no significa que toda la lógica GoldSrc esté disponible. El motor GoldSrc original no está publicado como código fuente.
- El builder genera una ROM N64 a partir de datos del usuario; no es un convertidor de ISO PS2 ni genera ELF.
- Los assets originales de Half-Life deben permanecer fuera del repositorio y ser aportados por el usuario en su propio proceso local.

## Archivos de referencia en v1.5.1

- `tools/bsp2n64.py`, `src/bsp.c`: conversión y runtime BSP.
- `src/pmove.c`, `valve_sdk/pm_shared/pm_shared.c`: integración del movimiento.
- `tools/mdl2n64.py`, `src/studio.c`: modelos y animación.
- `src/entities.c`, `src/npc.c`, `src/weapons.c`: lógica del juego.
- `src/sound.c`: audio, canales y caché.
- `src/render.c`: renderer específico N64; usar solo como referencia conceptual.
