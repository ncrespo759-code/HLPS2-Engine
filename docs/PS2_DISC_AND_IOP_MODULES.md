# PS2 disc boot, files and IOP modules

## Boot file

The disc boot configuration lives at `disc/SYSTEM.CNF` and starts `cdrom0:\\HLPS2.ELF;1`. The packaging step must copy the build output `ps2/hlps2.elf` to `disc/HLPS2.ELF` before an ISO is authored.

## Runtime resource layout

Game resources will live below `cdrom0:\\VALVE\\`. Suggested directories are `maps`, `models`, `materials`, `sound` and `resource`. These are staging locations only: the current diagnostic ELF does not yet implement a CD/DVD filesystem reader, resource manager, or Source asset loader. Raw Source BSP/MDL/VTF/VMT files are not automatically usable by the PS2 runtime; they need conversion and runtime loaders.

## SIO2MAN.IRX and PADMAN.IRX

These are IOP modules associated with controller support (SIO2 and pad). They are not dependencies for opening ordinary files from the game DVD. Do not add arbitrary copies of these binaries to the repository or disc. When controller support is implemented, load compatible modules from the PS2 environment/ROM or a properly licensed PS2SDK build, then initialize the pad library. Keep that work separate from CD/DVD file I/O.

## Next implementation milestones

1. Add and test a PS2 CD/DVD file-I/O layer using the PS2SDK interfaces supported by the selected toolchain.
2. Add a small boot-time probe that opens a known file below `cdrom0:\\VALVE\\`, reads a bounded number of bytes and prints the result through the debug screen.
3. Add the resource manager and converted runtime formats only after the file-I/O probe works in PCSX2 and on hardware.
4. Implement pad support independently; only then add the controller IOP module initialization.

A successful ELF build alone does not prove that a DVD can be mounted or that game files are being read.
