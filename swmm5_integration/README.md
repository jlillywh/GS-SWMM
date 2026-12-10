# swmm5.dll: EPA SWMM 5.2.4 plus the GS-SWMM LID API

The bridge needs a `swmm5.dll` with six extra functions that report the state of
each LID unit. Everything else in it is EPA SWMM 5.2.4, unchanged.

## Build

```
powershell -ExecutionPolicy Bypass -File swmm5_integration\build_swmm5.ps1
```

Needs git and Visual Studio 2022 (or its Build Tools) with the C++ workload.
The script:

1. downloads the EPA SWMM v5.2.4 source into `swmm5_integration/_swmm_src`
   (or use `-SwmmSource <folder>` for a copy you already have),
2. applies `swmm5_lid_api.patch`,
3. builds `swmm5.vcxproj` (Release x64, with EPA's build options `/fp:fast` and OpenMP)
   in `%TEMP%\gs_swmm_swmm5_build` (outside the repo, so cloud-synced folders
   cannot lock the build files),
4. copies `swmm5.dll` to the repo root and `swmm5.lib` to `lib/`.

Rebuild `GSswmm.dll` afterwards, since it links against `lib/swmm5.lib`.

## Files

| File | Purpose |
|---|---|
| `swmm5_lid_api.patch` | The change to EPA SWMM 5.2.4 (`lid.c`, `lid.h`, `include/swmm5.h`) |
| `build_swmm5.ps1` | Downloads, patches and builds |
| `swmm5.vcxproj` | Visual Studio project for `swmm5.dll`; exports are listed in `../swmm5.def` |

## What the patch adds

Two fields on SWMM's LID unit record (`TLidUnit` in `lid.h`), set each runoff step
in `evalLidUnit()`: `surfaceInflow` and `surfaceOutflow` (cfs). And six functions
at the end of `lid.c`:

| Function | Returns |
|---|---|
| `swmm_getLidUCount(subcatch)` | Number of LID units in the subcatchment (-1 for a bad index) |
| `swmm_getLidUName(subcatch, lid, name, size)` | Name of the LID control the unit uses |
| `swmm_getLidUStorageVolume(subcatch, lid)` | Water in all layers of all replicates at the end of the step (ft³ or m³) |
| `swmm_getLidUSurfaceInflow(subcatch, lid)` | Rainfall plus runoff onto the unit (flow units) |
| `swmm_getLidUSurfaceOutflow(subcatch, lid)` | Surface runoff leaving the unit (flow units) |
| `swmm_getLidUDrainFlow(subcatch, lid)` | Underdrain flow (flow units) |

- LID units are numbered 0, 1, 2 ... in the order they are listed for the
  subcatchment in `[LID_USAGE]`.
- Values use the project's own units, like `swmm_getValue`: flows in its
  `FLOW_UNITS`, volumes in ft³ (US) or m³ (SI).
- Storage volume is the sum of the layers at their end-of-step depths, as SWMM's
  LID code defines them: ponded surface water × the surface void fraction,
  pavement water in its pervious part, soil moisture × soil thickness, and
  storage-layer water × its void fraction. Vegetative swales use the trapezoidal
  channel volume at the current depth. For all other LID types it equals the
  volume in SWMM's own LID water balance.

## Checked

Against the swmm5.dll shipped with GS-SWMM 5.212, on the EPA LID example over a
full storm: all hydraulic results and all LID flows agree to rounding (about
1e-15), in US and SI units. Storage volumes agree except for swales, where 5.212
overstated the volume (it treated the swale as a full-width rectangle).
