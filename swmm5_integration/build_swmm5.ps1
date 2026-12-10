<#
.SYNOPSIS
    Builds swmm5.dll for GS-SWMM: EPA SWMM 5.2.4 plus the GS-SWMM LID API.

.DESCRIPTION
    1. Downloads the EPA SWMM v5.2.4 source into swmm5_integration\_swmm_src
       (skipped if it is already there, or if -SwmmSource points to a copy).
    2. Applies swmm5_lid_api.patch (six LID functions; see README.md).
    3. Builds swmm5.vcxproj (Release x64) with Visual Studio 2022 or its
       Build Tools, found with vswhere.
    4. Copies swmm5.dll to the repo root and swmm5.lib to lib\.

    Needs: git, and Visual Studio 2022 (or Build Tools) with the C++ workload.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File swmm5_integration\build_swmm5.ps1
#>
param(
    [string]$SwmmSource = ""   # optional: an existing EPA SWMM v5.2.4 checkout
)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$repo = Split-Path $here -Parent

# --- 1. EPA SWMM 5.2.4 source -------------------------------------------------
if ($SwmmSource -eq "") {
    $SwmmSource = Join-Path $here "_swmm_src"
    if (-not (Test-Path (Join-Path $SwmmSource "src\solver\lid.c"))) {
        Write-Host "Downloading EPA SWMM v5.2.4 source..."
        git -c core.autocrlf=false clone --quiet --depth 1 --branch v5.2.4 `
            https://github.com/USEPA/Stormwater-Management-Model.git $SwmmSource
        if ($LASTEXITCODE -ne 0) { throw "git clone failed" }
    }
}
$solver = Join-Path $SwmmSource "src\solver"
if (-not (Test-Path (Join-Path $solver "lid.c"))) { throw "No src\solver\lid.c in $SwmmSource" }

# --- 2. Apply the LID API patch (once) ----------------------------------------
$patch = Join-Path $here "swmm5_lid_api.patch"
if (Select-String -Path (Join-Path $solver "lid.c") -Pattern "GS-SWMM LID API" -Quiet) {
    Write-Host "LID API patch already applied."
} else {
    Write-Host "Applying swmm5_lid_api.patch..."
    git -C $SwmmSource apply --ignore-whitespace --whitespace=nowarn $patch
    if ($LASTEXITCODE -ne 0) { throw "Patch did not apply. Is this the v5.2.4 source?" }
}

# --- 3. Build ------------------------------------------------------------------
$vswhere = Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe"
if (-not (Test-Path $vswhere)) { throw "vswhere.exe not found: install Visual Studio 2022 or its Build Tools" }
$msbuild = & $vswhere -latest -products * -requires Microsoft.Component.MSBuild `
    -find "MSBuild\**\Bin\MSBuild.exe" | Select-Object -First 1
if (-not $msbuild) { throw "MSBuild not found: install the 'Desktop development with C++' workload" }

& $msbuild (Join-Path $here "swmm5.vcxproj") /nologo /v:minimal `
    /p:Configuration=Release /p:Platform=x64 "/p:SwmmSrc=$solver"
if ($LASTEXITCODE -ne 0) { throw "Build failed" }

# --- 4. Copy the results -------------------------------------------------------
$out = Join-Path $env:TEMP "gs_swmm_swmm5_build"   # built outside the repo: cloud-synced folders lock build files
Copy-Item (Join-Path $out "swmm5.dll") (Join-Path $repo "swmm5.dll") -Force
Copy-Item (Join-Path $out "swmm5.lib") (Join-Path $repo "lib\swmm5.lib") -Force
Write-Host "Built swmm5.dll (copied to the repo root) and lib\swmm5.lib."
