[CmdletBinding(SupportsShouldProcess, ConfirmImpact='High', DefaultParameterSetName='List')]
param(
    [Parameter(ParameterSetName='List')][switch]$List,
    [Parameter(ParameterSetName='Usage', Mandatory)][switch]$Usage,
    [Parameter(ParameterSetName='Clean', Mandatory)][switch]$Clean,
    [Parameter(ParameterSetName='Clean')][switch]$All,
    [ValidatePattern('^[a-z0-9]+(-[a-z0-9]+)*$')][string]$Scene,
    [ValidateSet('Blend','MP4')][string]$Source,
    [ValidatePattern('^[0-9a-f]{8,64}$')][string]$Hash
)
$ErrorActionPreference = 'Stop'
if ($Clean -and ([bool]$Scene -eq [bool]$All)) {
    throw 'Choose either -Clean -Scene <scene> or -Clean -All.'
}
function Invoke-FrameInventory([string[]]$Options) {
    $cmd = @('compose','run','--rm','-T','--pull','never','--entrypoint','python3',
             'post','-B','docker/frames.py') + $Options
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 -- docker @cmd
    } else {
        & docker @cmd
    }
    if ($LASTEXITCODE) { throw "Frame inventory failed (exit $LASTEXITCODE)." }
}

Push-Location $PSScriptRoot
try {
    $options = @()
    if ($Scene) { $options += @('--scene',$Scene.ToLowerInvariant()) }
    if ($Source) { $options += @('--source',$Source.ToLowerInvariant()) }
    if ($Hash) { $options += @('--hash',$Hash.ToLowerInvariant()) }
    if ($Usage) { $options += '--usage' }
    if ($All) { $options += '--all' }
    if ($Clean) { $options += '--clean' }
    $token = $null
    $summary = $null
    foreach ($line in (Invoke-FrameInventory $options)) {
        if ($line -match '^PLAN=([a-f0-9]{64})$') { $token = $Matches[1]; continue }
        if ($line -match '^Selected for deletion: (.+)$') { $summary = $Matches[1] }
        Write-Output $line
    }
    if ($Clean -and $token -and $PSCmdlet.ShouldProcess("Docker PNG cache /frames ($summary)",'Delete selected files')) {
        Invoke-FrameInventory ($options + @('--apply',$token))
    }
} finally {
    Pop-Location
}
