# PS2 disc layout

This directory is the staging root for a future HLPS2 bootable DVD.

Expected layout:

```text
disc/
  SYSTEM.CNF
  HLPS2.ELF        # default boot ELF: EE cube diagnostic
  HLPS2-FILEIO.ELF # optional DVD file-read diagnostic
  VALVE/
    HLPS2.TXT      # known test file for validating CD/DVD reads
    maps/          # converted PS2 runtime maps, not raw Source BSPs
    models/        # converted PS2 runtime models
    materials/     # converted PS2 runtime materials/textures
    sound/         # audio converted for the PS2 audio backend
    resource/      # optional game/UI resources
```

`SYSTEM.CNF` starts `HLPS2.ELF`. The optional `HLPS2-FILEIO.ELF` is a separate diagnostic that resets the IOP, embeds and loads the PS2SDK `iomanX.irx` and `fileXio.irx` modules, initializes fileXio, and attempts to read `cdrom0:\\VALVE\\HLPS2.TXT;1`. It displays the read result on screen. To test DVD reads, temporarily change the boot entry in SYSTEM.CNF to:

```text
BOOT2 = cdrom0:\\HLPS2-FILEIO.ELF;1
```

The file-I/O ELF is a build-time diagnostic until it has been tested in PCSX2 and on real PS2 hardware. A successful compile does not prove that the DVD drive or path works at runtime. The default ELF remains the native EE cube diagnostic; neither ELF is a playable Half-Life engine.

Keep Valve game data out of Git. Copy only assets from a game installation you are entitled to use, then convert them to documented PS2 runtime formats before placing them here.

`SIO2MAN.IRX` and `PADMAN.IRX` are not required for DVD file access. They are controller-related IOP modules and should only be added when the pad subsystem is implemented. The file-I/O test embeds the PS2SDK's open-source `iomanX.irx` and `fileXio.irx` from the toolchain; it does not redistribute proprietary Sony controller modules.
