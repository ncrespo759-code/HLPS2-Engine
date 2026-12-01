# PS2 DVD file-I/O diagnostic

## Why this uses fileXio

The PS2SDK's own `ee/rpc/filexio/samples/Makefile.sample` embeds `iomanX.irx` and `fileXio.irx` from `$(PS2SDK)/iop/irx` using `bin2c`, then links `-lfileXio -lpatches`. Its sample initializes RPC, resets and synchronizes the IOP, applies the SBV patches, loads both modules with `SifExecModuleBuffer`, and calls `fileXioInit()`.

HLPS2 follows that sample pattern in a separate `hlps2-fileio-test.elf`. It opens `cdrom0:\\VALVE\\HLPS2.TXT;1`, reads at most 255 bytes, closes the handle, and prints the result through the PS2SDK debug screen.

## Module distinction

- `iomanX.irx`: PS2SDK I/O manager extension required by this fileXio setup.
- `fileXio.irx`: PS2SDK fileXio IOP service.
- `SIO2MAN.IRX` / `PADMAN.IRX`: controller input modules; not needed for this DVD file-read test.

The two file-I/O IRXs are embedded from the PS2SDK Docker toolchain at build time. No proprietary Sony IRX is copied into this repository.

## Test status

GitHub Actions verifies that the diagnostic ELF compiles and that the staging artifact contains the known test file. Runtime success still requires launching `HLPS2-FILEIO.ELF` from a DVD image in PCSX2 and then on real hardware. Until those tests are recorded, do not treat file access as proven.
