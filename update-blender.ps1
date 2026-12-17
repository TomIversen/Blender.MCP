[CmdletBinding(DefaultParameterSetName='Check')]
param(
    [Parameter(ParameterSetName='Check')][switch]$Check,
    [Parameter(ParameterSetName='Update',Mandatory)][switch]$Update,
    [Parameter(ParameterSetName='Rollback',Mandatory)][switch]$Rollback
)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $action = $PSCmdlet.ParameterSetName.ToLowerInvariant()
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 -- python3 docker/update.py $action
    } else {
        & python3 docker/update.py $action
    }
    if ($LASTEXITCODE -ne 0) { throw "Blender $action failed (exit $LASTEXITCODE)." }
} finally {
    Pop-Location
}
