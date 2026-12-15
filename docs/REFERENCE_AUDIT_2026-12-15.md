# Revisión de referencias — 2026-12-15

## Estado comprobado

Esta revisión se hizo leyendo archivos actuales de las ramas por defecto y el estado de los PRs del repositorio propio. No se ejecutó una compilación ni una conversión de mapas en esta revisión.

- `retcon26/retcons-mod`: se inspeccionó el parser Source `tools/bspconv/bsp.py`, el conversor `convert.py` y el lector de modelos `models.py`. El historial visible incluye preparación de la versión 1.16.0 (commits de 2026-12-09); el changelog 1.16.0 ya no está presente en HEAD, así que no se atribuyen funciones nuevas solo por el número de versión.
- `retcon26/PS2-GMOD`: se releyeron `ps2/vu1_lit.vsm` y `ps2/mem.c`. La microprogramación VU1 documenta entrada de vértices, matriz modelo-a-pantalla, iluminación, niebla, culling y salida GIF con XGKICK.
- `ncrespo759-code/HLPS2-Engine`: PR #1 continúa abierto en borrador. Hay también un PR #2 independiente para staging de disco; su propio texto advierte que el ELF empaquetado sigue siendo el cubo diagnóstico y que no existe aún lectura de archivos desde CD/DVD.

## BSP: precisiones importantes

El parser Source exige firma `VBSP` y versión 19–21. Lee 64 descriptores de lump y descomprime lumps LZMA cuando el encabezado lo indica. El conversor separa GoldSrc con `is_goldsrc()`; no debe enviarse un BSP GoldSrc v30 al parser Source.

El conversor actual incluye una consideración explícita para Half-Life: Source:
- `FULL_RES_GAMES` contiene `hl1`, `hl1mp`, `valve`, `gearbox` y `bshift`.
- `content_dirs_for()` incorpora la carpeta del mod, las carpetas enumeradas en `gameinfo.txt` y `hl2` cuando existen.
- Para HL:S Deathmatch, el código comenta que parte de los materiales puede venir de la carpeta `hl1` vecina.
- La política especial de texturas HL1 conserva texturas paletizadas a mayor resolución que el límite general del tier, con límites propios high/low.

Conclusión: HL:S está contemplado en la ruta de conversión Source 1, pero la compatibilidad real depende de que el juego esté instalado con sus VPK/directorios montados correctamente y de que cada lump/entidad/material del mapa sea soportado. No se ha ejecutado una conversión de un BSP real en esta revisión.

## Modelos: límites exactos observados

El lector se describe expresamente como lector de Source Studio `.mdl + .vvd + .dx90.vtx`, con fallback a `.dx80.vtx`, `.sw.vtx` o `.vtx`. Usa `.phy` para extraer algunos datos físicos si existe.

La extracción normal crea una malla estática del primer body part/sub-model/skin y elige LOD según presupuesto de triángulos. La asignación ósea por vértice es rigid skinning: elige el hueso con mayor peso entre hasta tres influencias. Por tanto, no equivale a skinning completo de Source ni a soporte universal de todos los MDL/versiones. La animación/NPC requiere rutas separadas y adaptación específica.

## Consecuencia para PMAP y el runtime PS2

No declarar compatibilidad de extremo a extremo a partir de que el conversor acepte el BSP. La cadena de prueba requerida sigue siendo:

1. Inspección estructural y límites de lumps.
2. Resolución de materiales/texturas usando los montajes reales de `gameinfo.txt` y VPK.
3. Conversión de geometría, iluminación, displacements y entidades.
4. Exportación a formato de runtime PS2 y validación de todas las secciones.
5. Informe de bytes por categoría (geometría, texturas, PVS, colisión, entidades).
6. Carga y render en PCSX2; luego consola real.

El adaptador PMAP v6→v5 existente debe tratarse como experimental hasta que un PMAP real producido por el conversor supere el validador y sea leído por un runtime. No basta con los tests sintéticos.

## PS2: microprograma VU1 y memoria

El archivo `vu1_lit.vsm` de referencia documenta bloques de entrada con UV, normal y posición, parámetros de matriz/material/luz/fog, salida de GIF y XGKICK. El buffer de salida y el buffer de entrada están separados en VU memory; el comentario limita cada kick a 33 triángulos. Esta es una base útil para diseñar un test propio, pero no se debe copiar el microprograma ni asumir que sus layouts coinciden con HLPS2.

El código de memoria de PS2-GMOD mide el mayor bloque asignable mediante búsqueda binaria y elige HIGH si alcanza 18 MiB. La cifra aproximada de 24 MiB libres es comentario/estimación, no garantía. HLPS2 debe medir su propio heap y reservar buffers de DMA/GS/VU antes de elegir tier.

## Estado de HLPS2 y riesgos

- El Makefile actual separa el ELF estable de las pruebas VU1; conservar esa separación.
- PR #2 solo prepara un árbol de staging y SYSTEM.CNF. No es una ISO booteable validada ni un lector de CD/DVD.
- PR #1 reorienta el objetivo del repositorio, pero sigue en borrador; el README de `main` aún expresa el objetivo anterior de HL2.
- No se ha probado un BSP real de HL:S, carga PMAP en PCSX2, lectura desde DVD ni un sandbox jugable.
- No importar assets Valve/GMod ni binarios propietarios.

## Próximo cambio recomendado

Crear una prueba VU1 autónoma propia: entrada de tres vértices en coordenadas de modelo más una matriz 4x4; VU1 realiza transformación y proyección; VU1 genera su propio GIF packet con XGKICK. Mantener la CPU como referencia numérica y un ELF independiente. Solo después conectar lotes pequeños de mapa. En paralelo, usar un BSP HL:S suministrado localmente para validar el pipeline real; no almacenar ese BSP ni sus VPK en Git.
