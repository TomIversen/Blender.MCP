param(
    [Parameter(Mandatory, Position=0)][string]$Scene,
    [ValidateSet('Auto','Still','Video')][string]$Format = 'Auto'
)
& "$PSScriptRoot/docker/scene.ps1" verify $Scene CPU $Format
