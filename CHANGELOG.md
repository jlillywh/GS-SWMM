# Changelog

## [5.213] - 2026-12-09

### Fixed
- **SWMM errors during a run**: `swmm_step` returns 0 on success and a SWMM error code otherwise. The bridge treated positive codes as a normal end, closed SWMM and reported success; GoldSim then failed on the next step without a message. It now stops the run with SWMM's own error message.
- **Running past the end of the SWMM simulation**: the bridge kept stepping a finished simulation, so the outputs froze without a warning. It now stops with "GoldSim ran past the end of the SWMM simulation".
- **Setup errors left SWMM open**: an unknown name in the JSON ended initialization without closing SWMM. Cleanup now closes SWMM whenever it is open or started.
- **Calls after a failed setup** now return a message instead of a bare failure.
- **Swale storage volume**: `STORAGE_VOLUME` treated a vegetative swale as a full-width rectangle (about 2.6 times too large in the EPA LID example). It now uses the trapezoidal channel volume, as SWMM does.

### Changed
- `swmm5.dll` is now built reproducibly from EPA SWMM 5.2.4 plus `swmm5_integration/swmm5_lid_api.patch`, with `swmm5_integration/build_swmm5.ps1`. The patch has all six LID functions (the earlier integration files were missing `swmm_getLidUDrainFlow` and did not match SWMM 5.2.4's data structures). Hydraulic results and LID flows are unchanged.
- Default log level before the JSON is read is ERROR (was INFO); the log header shows the DLL version.
- `GSswmm.dll` no longer embeds the build folder's path.

### Added
- `tests/drive_bridge.py`: runs the bridge as GoldSim does, without GoldSim.

### Removed
- `swmm5_integration/SWMM5_LID_API_CODE.c`, `SWMM5_LID_API_PROTOTYPES.h`, `ADD_LID_INFLOW.md` (replaced by the patch), stale DLL copies and work logs in `tests/`, `UpgradeLog.htm`.

## [5.212] - 2026-02-01

### Added - LID API Extensions

**New SWMM5 API Functions** (requires rebuilding SWMM5 from source):
- `swmm_getLidUCount()` - Get number of LID units in a subcatchment
- `swmm_getLidUName()` - Get LID control name for a unit
- `swmm_getLidUStorageVolume()` - Get current storage volume
- `swmm_getLidUSurfaceInflow()` - Get inflow rate to LID
- `swmm_getLidUSurfaceOutflow()` - Get overflow rate from LID
- `swmm_getLidUDrainFlow()` - Get underdrain flow rate

**Bridge Enhancements**:
- Support for LID outputs using composite ID format (`Subcatchment/LIDControl`)
- Four LID properties: `STORAGE_VOLUME`, `SURFACE_INFLOW`, `SURFACE_OUTFLOW`, `DRAIN_FLOW`
- Complete water balance tracking for LID treatment trains
- Updated documentation with LID examples

**Files Added**:
- `SWMM5_LID_API_CODE.c` - Implementation code to add to SWMM5 source
- `SWMM5_LID_API_PROTOTYPES.h` - Function prototypes for SWMM5 header
- `ADD_LID_INFLOW.md` - Instructions for SWMM5 developers
- `DRAIN_FLOW_DIAGNOSTIC.md` - Troubleshooting guide

**Use Cases**:
- Contaminant transport modeling through LID treatment trains
- Detailed mass balance for rain barrels, infiltration trenches, planters, green roofs
- Real-time coupling with GoldSim Contaminant Transport Module

### Changed
- Updated README with LID support documentation
- Enhanced `SwmmGoldSimBridge.cpp` to handle LID properties
- Updated `swmm5.def` with new API exports

### Notes
- **Breaking Change**: Requires custom SWMM5 build with LID API extensions
- Standard EPA SWMM5 DLL will not work with LID outputs
- See `SWMM5_LID_API_CODE.c` for code to add to SWMM5 source

---

## [5.202] - Previous Version

- Original GoldSim-SWMM bridge functionality
- Support for standard SWMM outputs (nodes, links, subcatchments)
- JSON-based configuration
- Example models included
