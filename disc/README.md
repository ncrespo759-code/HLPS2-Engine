# PS2 disc layout

This directory is the staging root for a future HLPS2 bootable DVD.

Expected layout:

```text
disc/
  SYSTEM.CNF
  HLPS2.ELF       # copied from ps2/hlps2.elf by the packaging step
  VALVE/
    maps/         # converted PS2 runtime maps, not raw Source BSPs
    models/       # converted PS2 runtime models
    materials/    # converted PS2 runtime materials/textures
    sound/        # audio converted for the PS2 audio backend
    resource/     # optional game/UI resources
```

`SYSTEM.CNF` starts `HLPS2.ELF`. The current ELF is still the native EE cube diagnostic; it does not yet mount/read `VALVE/` or load game assets. Do not expect the folders alone to make the game playable.

Keep Valve game data out of Git. Copy only assets from a game installation you are entitled to use, then convert them to documented PS2 runtime formats before placing them here.

`SIO2MAN.IRX` and `PADMAN.IRX` are not required for DVD file access. They are controller-related IOP modules and should only be added when the pad subsystem is implemented. Do not redistribute proprietary Sony IRX binaries in this repository.
