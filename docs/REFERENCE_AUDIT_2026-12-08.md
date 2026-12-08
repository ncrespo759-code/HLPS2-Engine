# Reference audit — 2026-12-08

This note records a source-level audit of the public reference repositories as of 2026-12-08. It does not copy their implementation or game assets.

## Repository state

- `retcon26/PS2-GMOD`: latest observed commit `646027c3730c6c38ac4096f083585afd6c71c4dc` (2026-10-14), v1.3.0.
- `retcon26/retcons-mod`: latest observed commit `99fe6c485df6836e85de52f18334f923f549db04` (2026-10-29). Its parent commit documents v1.15.0; the newer commit adjusts train and prop conversion.
- `ncrespo759-code/HLPS2-Engine`: before this audit commit, branch `automation/ps2-sandbox-bsp-audit` was at `332761bac5ff18be5e2912fff1ac6fbcac7abaa6`; this note is committed as `9db6fa700c628605841d1e84eaf22cd71f0bff90`. PR #1 is open as draft. The default branch still describes the original Half-Life engine reconstruction, so the sandbox goal is not yet the repository's default-branch identity.

## Renderer findings: important correction to earlier summaries

PS2-GMOD v1.3.0 has more than a proof-of-concept VU1 path:

- `ps2/gu.c` describes the EE front end for PSP-style GU calls: vertex decoding, model/view/projection, lighting/fog, outcodes, CPU clipping, culling, projection and GIF packet generation.
- The same file sends map geometry through VIF1 to `vu1_map.vsm`; the VU1 program emits its own GIF packets on PATH1. EE-built GIF packets use VIF DIRECT/PATH2, with VIF FLUSH ordering when VU work is pending.
- `ps2/vu1_lit.vsm` is a separate VU1 microprogram for lit/textured models. The source comments specify model-to-screen transformation, ambient + directional lighting, fog, back-face culling and GIF output. The v1.3.0 commit says props, NPCs, ragdolls and first-person weapons use it when their model-space bounds do not require clipping.
- Therefore the reference's VU1 use is real geometry transformation, not merely prebuilt GIF submission. HLPS2-Engine's current triangle test remains a much smaller isolated diagnostic and must not be described as equivalent.

Reference sources:
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/gu.c
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/vu1_map.vsm
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/vu1_lit.vsm
- https://github.com/retcon26/PS2-GMOD/commit/646027c3730c6c38ac4096f083585afd6c71c4dc

## Memory, input, audio and filesystem

- `ps2/mem.c` probes the largest allocatable block, selects HIGH when it is at least 18 MiB, and otherwise selects LOW. Its comment estimates roughly 24 MiB free after program and renderer buffers; map loading can fall back to low-tier assets. This is a runtime measurement, not a fixed 24 MiB guarantee.
- `ps2/input.c` maps the DualShock 2 left stick to movement and right stick to look, with a 0.2 deadzone; buttons are translated to the engine's PSP-style input state.
- `ps2/audio.c` uses audsrv at 22050 Hz, 16-bit stereo and a 16-voice software mixer. Its mixer thread waits for IOP audio-buffer space before mixing and submitting the next block. Sound packs carry a source rate and per-entry rate divisor; voice playback computes a resampling step. These values are reference behavior, not yet an HLPS2 implementation.
- `ps2/pakfs.c` is the reference package filesystem implementation. HLPS2 currently has inspection/conversion utilities, not an integrated runtime package filesystem.

Reference sources:
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/mem.c
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/input.c
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/audio.c
- https://github.com/retcon26/PS2-GMOD/blob/main/ps2/pakfs.c

## BSP/model pipeline: current interpretation

The existing audit in [BSPCONV_PORT_PLAN.md](BSPCONV_PORT_PLAN.md) remains a source-code capability assessment, not a successful conversion of a real Half-Life: Source map. Source 1 VBSP and GoldSrc BSP are separate input paths. The model reader is for Source Studio model families and requires companion vertex/index data; a successful header parse alone does not prove every model version or animation feature is supported.

Before claiming end-to-end Half-Life: Source compatibility, test a user-supplied map and its mounted game content through:
1. BSP structural inspection and lump bounds validation.
2. Material and texture resolution through the actual Source search paths.
3. Static world geometry conversion, displacement handling and entity filtering.
4. PMAP export, v5 validation and size/memory-budget reporting.
5. Runtime loading and rendering in PCSX2, then hardware if available.

## HLPS2-Engine next engineering steps

1. Keep the current stable EE diagnostic ELF isolated.
2. Build a standalone VU1 triangle test that uploads model-space vertices and a transform matrix to VU1, performs the transform in VU1, and submits the resulting GIF packet. Add a CPU reference calculation and compare output coordinates in a host-side test where possible.
3. Only after that test is independently validated, add a small map-batch VU1 path; keep clipped/out-of-guard-band triangles on an EE fallback.
4. Implement an explicit runtime memory budget and report largest free block, total heap, map geometry, textures, collision and entity allocations separately.
5. Add independent platform modules for pad, audio and package filesystem; do not import old Xash3D patches.
6. Keep proprietary game data out of Git. Conversion tools should accept paths to a user's own installed game data.

## Validation status

This audit is based on source inspection of public repositories. No new build, real BSP conversion, PCSX2 boot, or physical-console test was run for this note. The previously recorded CI run #89 belongs to the existing branch history and is not evidence that the new VU1 implementation described above has been integrated into HLPS2-Engine.
