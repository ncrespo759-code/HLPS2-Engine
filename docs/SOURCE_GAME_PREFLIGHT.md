# Source game installation preflight

**Added:** 1 December 2026  
**Tool:** \`tools/asset_pipeline/preflight_source_game.py\`

This utility prepares a local Half-Life: Source / Source 1 installation for a later
real-map conversion test. It does not convert BSP files, extract game content, or
copy proprietary assets into this repository.

## Run against a local installation

From the repository root:

~~~sh
python tools/asset_pipeline/preflight_source_game.py --game-dir "C:/path/to/Half-Life Source/hl1"
~~~

To inspect one map:

~~~sh
python tools/asset_pipeline/preflight_source_game.py --game-dir "C:/path/to/Half-Life Source/hl1" --map "maps/d1_trainstation_01.bsp" --json
~~~

If \`gameinfo.txt\` uses \`|all_source_engine_paths|\`, provide the engine root explicitly:

~~~sh
python tools/asset_pipeline/preflight_source_game.py --game-dir "C:/path/to/Half-Life Source/hl1" --engine-root "C:/path/to/SourceEngine"
~~~

The exact paths vary by installation. The tool deliberately leaves unknown macros
unresolved instead of guessing their meaning.

## What it checks

- Reads the game's \`gameinfo.txt\` and identifies the declared game name.
- Lists \`Game\`, \`Game+Mod\`, \`Mod\`, and \`Platform\` search paths.
- Expands \`|gameinfo_path|\` and, when supplied, \`|all_source_engine_paths|\`.
- Scans \`maps/*.bsp\` or inspects the map selected with \`--map\`.
- Uses \`inspect_bsp.py\` to validate Source VBSP / GoldSrc headers and lump bounds.
- Marks Source 1 VBSP v19-v21 as a parser candidate, not as a guaranteed successful conversion.

## Important limitations

A BSP header proves only the BSP engine format. It cannot prove that a map came
from Half-Life: Source rather than another Source 1 game. The declared game name
comes from the selected folder's \`gameinfo.txt\`; mounted content paths must still
be checked against the actual installation.

The preflight does not run \`tools/bspconv\`, parse every BSP record, resolve every
VMT/VTF dependency, or load a PMAP in PCSX2. It is a safe first diagnostic before
a user supplies a real map for conversion testing.

No Valve or Garry's Mod content is written to the repository. Keep local maps,
models, materials, sounds, and extracted archives outside Git.
