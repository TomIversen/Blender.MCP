param(
    [Parameter(Mandatory, Position=0)][string]$Scene,
    [ValidateSet('CUDA','CPU')][string]$Device = 'CUDA',
    [ValidateSet('Auto','Still','Video')][string]$Format = 'Auto'
)
& "$PSScriptRoot/docker/scene.ps1" render $Scene $Device $Format
