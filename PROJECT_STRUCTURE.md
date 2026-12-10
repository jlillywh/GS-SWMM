# GSswmm Project Structure

## Root Directory

### Core Files
- **README.md** - Main documentation
- **CHANGELOG.md** - Version history
- **SwmmGoldSimBridge.cpp** - Bridge implementation
- **MappingLoader.cpp** - JSON configuration loader
- **generate_mapping.py** - Mapping generator script
- **swmm5.dll** - SWMM runtime (custom build with LID API)
- **swmm5.def** - DLL export definitions

### Build Files
- **GSswmm.sln** - Visual Studio solution
- **GSswmm.vcxproj** - Project file
- **SwmmGoldSimBridge.json** - Example configuration

## Folders

### `/swmm5_integration/`
Builds `swmm5.dll` from EPA SWMM 5.2.4 plus the LID API (see its README)
- `swmm5_lid_api.patch` - The change to EPA SWMM 5.2.4
- `build_swmm5.ps1` - Downloads, patches and builds
- `swmm5.vcxproj` - Visual Studio project for `swmm5.dll`

### `/include/`
Header files
- `swmm5.h` - SWMM API header (with LID extensions)
- `MappingLoader.h` - Mapping loader header

### `/lib/`
Import libraries
- `swmm5.lib` - SWMM import library

### `/examples/`
Example SWMM models with GoldSim integration
- `Simple_Model/` - Basic example
- `SiteDrainageModel/` - Multi-subcatchment
- `PumpControl/` - Structure control
- `LID Treatment/` - LID treatment train

### `/tests/`
Test files and validation scripts

### `/scripts/`
Build and utility scripts

## Key Features

**Version 5.212** includes:
- Standard SWMM outputs (nodes, links, subcatchments)
- LID unit outputs (storage, inflow, outflow, drain)
- JSON-based configuration
- Real-time coupling with GoldSim
- Complete water balance tracking
