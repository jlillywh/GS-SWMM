# GS-SWMM: GoldSim-SWMM Bridge

**Version 5.213** - Real-time coupling between GoldSim and EPA SWMM5

## Overview

GS-SWMM is a bridge DLL that enables real-time coupling between [GoldSim](https://www.goldsim.com/) dynamic simulation software and [EPA SWMM5](https://www.epa.gov/water-research/storm-water-management-model-swmm) stormwater model. This integration allows you to:

- **Control SWMM from GoldSim** - Override rainfall, pump settings, and lateral flows during simulation
- **Access SWMM results in real-time** - Read flows, depths, volumes, and storage at each timestep
- **Model contaminant transport** - Track pollutant fate through stormwater systems and LID treatment trains
- **Couple models** - Integrate SWMM hydraulics with GoldSim's contaminant transport, economics, or decision models

### Key Features

- **JSON-based configuration** - Simple mapping between SWMM elements and GoldSim inputs/outputs
- **Automatic mapping generation** - Python script creates configuration from your SWMM model
- **LID treatment train support** - Access individual LID unit storage, inflow, overflow, and drain flows
- **Complete examples included** - Four working models to get you started quickly
- **No SWMM GUI needed** - Runs entirely through the API during GoldSim simulation

### Use Cases

- **Contaminant fate modeling** - Track pollutants through stormwater systems with detailed hydraulics
- **Real-time control** - Implement adaptive control strategies for pumps and gates
- **Treatment train analysis** - Model water quality through series of LID practices
- **Integrated modeling** - Combine stormwater hydraulics with watershed processes, economics, or risk analysis

## What's New in 5.213

- **Clear errors instead of silent failures**: a SWMM error during a run now stops GoldSim with SWMM's own message; running GoldSim past the end of the SWMM simulation stops with a message instead of freezing the outputs; a failed setup no longer leaves SWMM open.
- **Correct swale storage**: `STORAGE_VOLUME` for vegetative swales now uses the swale's trapezoidal shape (earlier builds overstated it about 2.6 times in the EPA LID example).
- **Fully rebuildable `swmm5.dll`**: one script downloads EPA SWMM 5.2.4, applies the LID API patch and builds it (see [Building from Source](#building-from-source)).
- **`tests/drive_bridge.py`**: runs the bridge the way GoldSim does, without GoldSim, to check a model setup quickly.

See [CHANGELOG.md](CHANGELOG.md) for details.

## System Requirements

### Required Software

- **Windows 10 or 11** (64-bit)
- **GoldSim 15.0 or later** ([Download GoldSim](https://www.goldsim.com/))
- **GS-SWMM Bridge DLLs** (included in release):
  - `GSswmm.dll` - Bridge interface (v5.213)
  - `swmm5.dll` - EPA SWMM 5.2.4 plus six LID API functions

**Note:** The bridge needs the `swmm5.dll` from the release (or one built with `swmm5_integration/build_swmm5.ps1`): the standard EPA SWMM DLL lacks the LID functions and will not load.

### Optional Tools

- **Python 3.11 or later** - Only needed if you want to regenerate configuration files
  - Not required to run the examples (pre-generated configs included)
  - Used for `generate_mapping.py` script

### Compatibility Notes

- **GoldSim versions**: Tested with GoldSim 15
- **SWMM versions**: EPA SWMM 5.2.4 plus the GS-SWMM LID API (`swmm5_integration/swmm5_lid_api.patch`)
- **Operating System**: Windows only (SWMM API is Windows-specific)
- **Architecture**: 64-bit only

## Getting Started

### Try the Example Models

Four complete working examples are included to help you understand how GS-SWMM works ([Download Latest Release](https://github.com/jlillywh/GS-SWMM/releases/latest)):

**Example 1 - Simple Model**
- Simple kinematic wave model with precipitation gage
- Includes a pond that drains via orifice
- GoldSim controls rainfall and receives catchment runoff, pond volume, and outfall flow
- Best for learning the basics
<img width="826" height="602" alt="image" src="https://github.com/user-attachments/assets/19133f6d-11ae-4900-8eb8-6d909bb11406" />


**Example 2 - Site Drainage**
- EPA SWMM example model with 7 subcatchments
- Uses dynamic wave routing with pipes leading to outfall
- GoldSim controls precipitation for all subcatchments
- Demonstrates multi-subcatchment coupling
<img width="735" height="634" alt="image" src="https://github.com/user-attachments/assets/5633a031-0575-402e-bd60-abec64c717c8" />


**Example 3 - Pump Control**
- EPA SWMM pump control example
- Overrides SWMM's built-in pump rules with GoldSim controller
- Uses deadband control based on pond water level
- Demonstrates real-time structure control from GoldSim
<img width="856" height="604" alt="image" src="https://github.com/user-attachments/assets/f046993a-eba5-4e53-90df-ebe8bad0feca" />

**Example 4 - LID Treatment**
- EPA SWMM "Low Impact Development" example model
- Demonstrates green infrastructure (bioretention, rain gardens, permeable pavement)
- Includes multiple LID units with detailed water balance tracking
- GoldSim can monitor LID performance metrics (infiltration, evaporation, drainage)
- **Documentation:** See `LID Model.txt` included with the example for detailed model description
- **Note:** This is the standard EPA SWMM LID example - refer to EPA SWMM documentation for LID design details
<img width="1447" height="1000" alt="image" src="https://github.com/user-attachments/assets/041eb000-dfe2-4309-9498-44cc1f95b9c5" />


**To run an example:**
1. Download and extract the release package
2. Open the included GoldSim model (`.gsm` file)
3. Press F5 to run
4. Examine the results and model structure

Each example includes all necessary files (DLLs, SWMM model, JSON config, GoldSim model).

---

## Building Your Own Integration

Once you've explored the examples, follow these steps to integrate your own SWMM model with GoldSim:

### Step 1: Prepare Your SWMM Model

Create or open your SWMM model (`.inp` file) and verify it runs correctly in EPA SWMM.

### Step 2: Generate Configuration File

The bridge requires a JSON configuration file (`SwmmGoldSimBridge.json`) that maps SWMM elements to GoldSim inputs/outputs. You can start with an example and modify it yourself, or you can use the included Python script to generate this file:

**Basic usage (auto-generates all outputs):**
```bash
python generate_mapping.py model.inp
```

This creates `SwmmGoldSimBridge.json` with:
- **ElapsedTime** as input (always included automatically)
- **These outputs** from your model:
  - Storage nodes → VOLUME
  - Outfalls → FLOW
  - Pumps, Orifices, Weirs → FLOW
  - Subcatchments → RUNOFF
  - Junctions and conduits are not added automatically; name them with `--output` (junction → INFLOW, conduit → FLOW)

**Specify controllable inputs:**
```bash
# Control ONLY rainfall from rain gage R1 (plus ElapsedTime)
python generate_mapping.py model.inp --input R1

# Control ONLY these specific elements (plus ElapsedTime)
python generate_mapping.py model.inp --input R1 --input PUMP1 --input J2
```

**Important:** The `--input` flag specifies exactly which elements you want to control. If you don't use `--input`, you'll only have ElapsedTime as an input (no controllable elements).

**Specify exact outputs you need:**
```bash
# Only monitor specific elements
python generate_mapping.py model.inp --input R1 --output SUB1 --output POND1 --output OUT1
```

**Available arguments:**
- `--input` or `-i` : Specify controllable input by element name (repeatable)
  - Only the elements you specify will be controllable inputs
  - ElapsedTime is always included automatically as input[0]
  - Rain gages: Controls rainfall intensity
  - Pumps/Orifices/Weirs: Controls setting (0.0 to 1.0)
  - Junctions/Storage: Controls lateral inflow
- `--output` or `-o` : Specify output by element name (repeatable)
  - Only the elements you specify will be outputs
  - If omitted, the outputs listed above are added (storage, outfalls, orifices, weirs, pumps, subcatchments)
- `--lid-outputs` : Add one `STORAGE_VOLUME` output for every LID unit in `[LID_USAGE]` (see [LID Support](#lid-low-impact-development-support))
- `--output-file` or `-f` : Specify output filename (default: SwmmGoldSimBridge.json)

The generator writes `"logging_level": "INFO"`. For normal runs change it to `"ERROR"`: at INFO the bridge writes several log lines every time step (see [Logging](#logging)).

The generator also writes `inp_file_hash` (an MD5 of the `.inp` without comments) as a record of the model the mapping was made from. The bridge does not read or check it.

**Customizing the JSON:**

After generation, you can manually edit `SwmmGoldSimBridge.json` to:
1. **Remove unwanted outputs** - Delete entries you don't need to monitor
2. **Change properties** - For example, change storage from VOLUME to DEPTH
3. **Adjust logging** - Set `logging_level` to "DEBUG", "INFO", "ERROR", or "OFF"

**Example: Simple Model Configuration**

Here's the actual JSON from the Simple Model example (generated with `python generate_mapping.py model.inp --input R1 --output S1 --output POND --output OUT1`):

```json
{
  "version": "1.0",
  "logging_level": "ERROR",
  "inp_file_hash": "5245d86855c599addf209ec8ff2956ca",
  "input_count": 2,
  "output_count": 3,
  "inputs": [
    {
      "index": 0,
      "name": "ElapsedTime",
      "object_type": "SYSTEM",
      "property": "ELAPSEDTIME"
    },
    {
      "index": 1,
      "name": "R1",
      "object_type": "GAGE",
      "property": "RAINFALL"
    }
  ],
  "outputs": [
    {
      "index": 0,
      "name": "S1",
      "object_type": "SUBCATCH",
      "property": "RUNOFF",
      "swmm_index": 0
    },
    {
      "index": 1,
      "name": "POND",
      "object_type": "STORAGE",
      "property": "VOLUME",
      "swmm_index": 0
    },
    {
      "index": 2,
      "name": "OUT1",
      "object_type": "OUTFALL",
      "property": "FLOW",
      "swmm_index": 0
    }
  ]
}
```

This configuration (this model uses US units with `FLOW_UNITS CFS`):
- **Input[0]**: ElapsedTime (required placeholder; the bridge does not use its value)
- **Input[1]**: Rainfall intensity for rain gage R1 (in/hr)
- **Output[0]**: Subcatchment S1 runoff (CFS)
- **Output[1]**: POND storage volume (cubic feet)
- **Output[2]**: OUT1 outfall flow (CFS)

Inputs and outputs, including LID outputs, use the SWMM model's own units: flows in its `FLOW_UNITS` (CFS, GPM, MGD, CMS, LPS or MLD), depths in ft or m, volumes in ft³ or m³, rainfall in in/hr or mm/hr.

### Step 3: Set Up Your Working Directory

```
Your_Model_Directory/
├── GSswmm.dll                  (from release)
├── swmm5.dll                   (from release)
├── model.inp                   (your SWMM model)
├── SwmmGoldSimBridge.json      (generated in step 2)
└── YourModel.gsm               (your GoldSim model)
```

**The SWMM file must be named `model.inp`**: the bridge always opens `model.inp` and `SwmmGoldSimBridge.json` in GoldSim's working folder (the model's folder), and writes `model.rpt`, `model.out` and `bridge_debug.log` there. Rename your `.inp` (or copy it) to `model.inp`.

### Step 4: Configure GoldSim External Element

In GoldSim, add an External element with these settings:

- **DLL File**: `GSswmm.dll`
- **Function Name**: `SwmmGoldSimBridge` (case-sensitive!)
- **Unload DLL after each use**: ☐ Unchecked
- **Run Cleanup after each realization**: ☑ Checked
- **Run in separate process space**: ☑ Checked (required: `GSswmm.dll` is 64-bit and GoldSim is a 32-bit program, so GoldSim loads it in its 64-bit helper, `DLLServer64.exe`; unchecked, the DLL fails to load)

Click "Get Argument Info" to verify the input/output counts match your JSON configuration.

To check a setup before opening GoldSim, run `python tests/drive_bridge.py <model folder> <steps>`: it calls the bridge exactly as GoldSim does, feeding zero inputs, and reports any setup error and how many steps SWMM can run.

### Step 5: Match Time Steps

**CRITICAL**: Set GoldSim's Basic Time Step to match SWMM's `ROUTING_STEP` in `model.inp`, and its duration to SWMM's (`START_DATE`/`START_TIME` to `END_DATE`/`END_TIME`). Each GoldSim step advances SWMM one routing step; if GoldSim asks for a step after SWMM's end, the run stops with "GoldSim ran past the end of the SWMM simulation".

Check your SWMM model's `[OPTIONS]` section for these values.

**IMPORTANT**: When using Dynamic Wave (DYNWAVE) routing, you must set `VARIABLE_STEP 0` in your SWMM model options to disable variable timesteps. Variable timesteps cause inconsistent results between standalone SWMM and API coupling. See "Variable Timestep Limitation" section below for details.

### Step 6: Connect Inputs and Outputs

Map your GoldSim elements to the External element's inputs/outputs:

- **Input[0]**: Always ElapsedTime (connect to GoldSim's `ETime`). The slot must exist, but the bridge does not use the value: it does not check that GoldSim and SWMM time agree, so matching the time steps (Step 5) is up to you.
- **Input[1+]**: Your controllable elements (rainfall, pump settings, etc.)
- **Outputs**: SWMM results (flows, volumes, depths, etc.)

The order in GoldSim follows each entry's `index` in the JSON. Keep the indexes 0, 1, 2, ... with no gaps: the bridge writes each output to the slot its `index` names.

Check your `SwmmGoldSimBridge.json` file to see the exact mapping and indices.

### Step 7: Run Your Simulation

Press F5 or Simulation → Run.

---

## How It Works

1. **Config**: Bridge loads `SwmmGoldSimBridge.json` defining input/output mappings
2. **Init**: Opens `model.inp`, starts SWMM, resolves element names to indices
3. **First call (time 0)**: returns SWMM's initial state and stores GoldSim's inputs
4. **Each later call**: applies the inputs stored on the previous call → calls `swmm_step()` once (one SWMM routing step) → returns the outputs at the end of that step → stores the new inputs. So the outputs at a GoldSim time are the result of the inputs over the step that just ended.
5. **Cleanup**: Closes SWMM at end of realization

## Input/Output Mapping

The JSON file defines which SWMM elements map to GoldSim inputs/outputs.

### Supported Inputs (from GoldSim → SWMM)
- **ElapsedTime** (SYSTEM) - Required placeholder in slot 0; its value is not used
- **Rainfall** (GAGE) - Override timeseries rainfall
- **Pump/Orifice/Weir settings** (LINK) - Control structures (0.0 to 1.0)
- **Node lateral flows** (NODE) - External inflow/outflow

### Supported Outputs (from SWMM → GoldSim)

Units are the model's own (flow in its `FLOW_UNITS`, depth ft or m, volume ft³ or m³), LID outputs included.

| `object_type` | `property` | Value |
|---|---|---|
| SUBCATCH | RUNOFF | Runoff rate |
| STORAGE | VOLUME, DEPTH, INFLOW | Stored volume, water depth, total inflow |
| JUNCTION | INFLOW, DEPTH | Total inflow, water depth |
| OUTFALL | FLOW (or INFLOW), DEPTH | Discharge, water depth |
| NODE | VOLUME, DEPTH, INFLOW (FLOW) | Any node |
| PUMP, ORIFICE, WEIR, OUTLET, CONDUIT, LINK | FLOW | Link flow |
| LID | STORAGE_VOLUME, SURFACE_INFLOW, SURFACE_OUTFLOW, DRAIN_FLOW | See below |

- **LID unit data** (LID) - Storage volume, inflow rate, overflow rate, drain flow rate
  - Enables detailed treatment train modeling
  - See [LID Support](#lid-low-impact-development-support) section below

**Complete reference**: See input/output property codes in `include/swmm5.h`

## LID (Low Impact Development) Support

The bridge supports accessing storage volumes and flow rates from individual LID units deployed in subcatchments. This enables detailed contaminant transport modeling through LID treatment trains.

### Composite ID Format

LID outputs use a composite ID format to reference specific LID units:

```
SubcatchmentName/LIDControlName
```

**Example:** `S1/InfilTrench` refers to the "InfilTrench" LID control deployed in subcatchment "S1".

### Generating LID Outputs

Use the `--lid-outputs` flag with the mapping generator:

```bash
python generate_mapping.py model.inp --lid-outputs
```

This discovers all LID deployments in the `[LID_USAGE]` section and adds one `STORAGE_VOLUME` output for each, after any other outputs. (Without `--output`, the default outputs listed in Step 2 come first.) To get the other properties, add entries by hand (Step 2 below).

**Example generated entry:**
```json
{
  "outputs": [
    {
      "index": 0,
      "name": "S1/InfilTrench",
      "object_type": "LID",
      "property": "STORAGE_VOLUME",
      "swmm_index": 0
    }
  ]
}
```

### LID Output Properties

Supported LID properties:
- **STORAGE_VOLUME** - Water stored in all layers (surface, pavement, soil, storage) of all replicate units together, at the end of the step (ft³ or m³). It equals the stored volume in SWMM's own LID water balance; for swales it is the trapezoidal channel volume at the current depth.
- **SURFACE_INFLOW** - Rainfall plus runoff entering the LID surface (flow units)
- **SURFACE_OUTFLOW** - Surface runoff leaving the LID, for example overflow when it is full (flow units)
- **DRAIN_FLOW** - Underdrain flow (flow units)

If a subcatchment has the same LID control more than once in `[LID_USAGE]`, the name matches the first one listed.

### How to Access LID Outputs

**Step 1: Generate mapping with LID outputs**
```bash
python generate_mapping.py model.inp --lid-outputs
```

**Step 2: Customize properties in JSON**

Edit the generated `SwmmGoldSimBridge.json` to specify which properties you need:

```json
{
  "outputs": [
    {
      "index": 0,
      "name": "S4/Planters",
      "object_type": "LID",
      "property": "SURFACE_INFLOW"
    },
    {
      "index": 1,
      "name": "S4/Planters",
      "object_type": "LID",
      "property": "STORAGE_VOLUME"
    },
    {
      "index": 2,
      "name": "S4/Planters",
      "object_type": "LID",
      "property": "DRAIN_FLOW"
    },
    {
      "index": 3,
      "name": "S4/Planters",
      "object_type": "LID",
      "property": "SURFACE_OUTFLOW"
    }
  ]
}
```

**Step 3: Use in GoldSim**

The outputs appear in order in your GoldSim External element:
- Output[0] = Planter inflow rate
- Output[1] = Planter storage volume
- Output[2] = Planter drain flow
- Output[3] = Planter overflow

In GoldSim, you can track water (and contaminant mass) through each treatment stage.

### LID Types and Their Outputs

Different LID types have different flow paths:

| LID Type | Inflow | Storage | Drain Flow | Overflow |
|----------|--------|---------|------------|----------|
| Rain Barrel | ✓ | ✓ | ✓ (slow) | ✓ |
| Infiltration Trench | ✓ | ✓ | - | ✓ |
| Bioretention/Planter | ✓ | ✓ | ✓ | ✓ |
| Porous Pavement | ✓ | ✓ | ✓ | rare |
| Green Roof | ✓ | ✓ | ✓ | ✓ |
| Vegetative Swale | ✓ | ✓ | - | ✓ |

**Notes:**
- Rain barrels drain slowly between storms (low drain flow during events)
- Porous pavement rarely overflows (designed to infiltrate everything)
- Infiltration trenches and swales don't have underdrains (infiltrate to native soil)
- Use `SURFACE_OUTFLOW` for overflow, `DRAIN_FLOW` for underdrain discharge

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "GoldSim ran past the end of the SWMM simulation" | GoldSim's duration is longer than SWMM's; match them (Step 5) |
| A SWMM error message (e.g. "ERROR 187 ...") | SWMM rejected the model or failed during the run; the message is SWMM's own, and `model.rpt` has details |
| "SWMM is not running: its initialization failed" | An earlier setup error; read the first error GoldSim showed, or `bridge_debug.log` |
| "Cannot load DLL" | Copy `GSswmm.dll` and `swmm5.dll` to model directory |
| "Cannot find function" | Function name is `SwmmGoldSimBridge` (case-sensitive) |
| "Mapping file not found" | Put `SwmmGoldSimBridge.json` in the model directory (generate it with `generate_mapping.py`, or copy it from an example) |
| "File not found" error | The SWMM file must be named `model.inp` and sit in the model directory |
| "Element not found" / "LID unit not found" | A name in the JSON does not match the `.inp`; fix it and run again |
| Staircase patterns in results | GoldSim timestep must match SWMM ROUTING_STEP. For DYNWAVE routing, set `VARIABLE_STEP 0` in SWMM options |
| Orifice flow oscillations | Switch from DYNWAVE to KINWAVE routing for better stability |
| Runoff always zero | Verify rainfall input is being passed correctly, check `bridge_debug.log` |
| Simulation crashes | Enable "Run Cleanup after each realization" in GoldSim |

## Building from Source

**Requirements**: Visual Studio 2022 (or its Build Tools) with the C++ workload, and git.

**GSswmm.dll** (the bridge): open `GSswmm.sln`, select "Release | x64", Build → Build Solution. Output: `x64/Release/GSswmm.dll`. Or from a command prompt:

```
msbuild GSswmm.sln /p:Configuration=Release /p:Platform=x64
```

**swmm5.dll** (EPA SWMM 5.2.4 + the LID API):

```
powershell -ExecutionPolicy Bypass -File swmm5_integration\build_swmm5.ps1
```

The script downloads the EPA SWMM v5.2.4 source, applies `swmm5_integration/swmm5_lid_api.patch`, builds it, and copies `swmm5.dll` to the repo root and `swmm5.lib` to `lib/` (the bridge links against `lib/swmm5.lib`, so rebuild the bridge afterwards). The patch adds six functions to SWMM's `lid.c` and two fields to its LID unit record; nothing else in SWMM changes, so all other results are EPA SWMM 5.2.4's own. See [swmm5_integration/README.md](swmm5_integration/README.md).

**Check a build without GoldSim**: `python tests/drive_bridge.py <folder with GSswmm.dll, swmm5.dll, model.inp and the JSON> <steps>` runs the bridge as GoldSim does and prints the first and last outputs.

## API Reference

### Method IDs

| ID | Method | Description |
|----|--------|-------------|
| 0 | XF_INITIALIZE | Initialize SWMM model |
| 1 | XF_CALCULATE | Run one time step |
| 2 | XF_REP_VERSION | Return DLL version (5.213) |
| 3 | XF_REP_ARGUMENTS | Return input/output counts from JSON |
| 99 | XF_CLEANUP | Cleanup and release resources |

### Status Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Failure |
| -1 | Failure with error message |

## Logging

Control log level in `SwmmGoldSimBridge.json`:

```json
{
  "version": "1.0",
  "logging_level": "INFO",
  ...
}
```

**Log Levels:**
- `"OFF"` or `"NONE"` - No logging
- `"ERROR"` - Errors only (recommended for normal runs)
- `"INFO"` - Errors + every call, input and step (several lines per time step: large files and slower runs on long simulations; use for setting up)
- `"DEBUG"` - INFO + every output value

Without a `logging_level` the bridge uses ERROR. `generate_mapping.py` writes INFO, which helps while setting up; set ERROR once the model works.

Logs write to `bridge_debug.log` in your model directory. The level is read when the JSON is first loaded, so after changing it close and reopen GoldSim (or the model) - no rebuild needed.

## Architecture

- **SwmmGoldSimBridge.cpp**: Main bridge, loads JSON, drives simulation
- **MappingLoader.cpp/h**: Parses JSON config
- **generate_mapping.py**: Generates JSON from SWMM `.inp` file
- **swmm5.h**: SWMM API header

## Known Limitations

### Variable Timestep Limitation (DYNWAVE Only)

**Issue**: When using Dynamic Wave routing with variable timesteps (`VARIABLE_STEP > 0`), results from API coupling may not match standalone EPA SWMM. Subcatchment runoff can appear to "stair-step" and peak flows may be underestimated.

**Root Cause**: EPA SWMM with variable timesteps takes many small adaptive internal steps (0.5s, 1s, 2s) based on hydraulic conditions, even when `ROUTING_STEP` is set to minutes. The API only returns the final state after all sub-steps complete, missing intermediate runoff calculations.

**Solution**: Disable variable timesteps for API coupling:

```
VARIABLE_STEP        0
```

This forces SWMM to use fixed timesteps equal to `ROUTING_STEP`, ensuring:
- Consistent behavior at each API call
- Runoff values update predictably
- Results match between API and standalone SWMM
- Peak flows are accurately captured

**Recommended Settings for API Coupling**:
```
ROUTING_STEP         0:00:15    # Fixed timestep (15 seconds recommended)
WET_STEP             00:00:15   # Match routing step for smooth runoff
REPORT_STEP          00:00:15   # Match for consistent reporting
VARIABLE_STEP        0          # REQUIRED: Disable variable stepping
```

**Note**: KINWAVE routing is not affected by this issue and works fine with any timestep settings.

### Time

The ElapsedTime input is not checked, so a GoldSim step that differs from SWMM's routing step is not detected: each GoldSim step simply advances SWMM one routing step (see Step 5).

### Water Quality Not Supported

The SWMM5 API doesn't expose pollutant concentrations during live simulation. Only hydraulic properties (flow, depth, volume) are accessible in real-time. Water quality results are only available in the `.out` file after simulation completion.


## License

MIT License - see [LICENSE](LICENSE) file for details.

This software integrates with EPA SWMM5 (public domain) and GoldSim (commercial software). The bridge itself is open source under the MIT License.
