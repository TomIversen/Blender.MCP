param([Parameter(Mandatory, Position=0)][string]$Scene)
& "$PSScriptRoot/docker/scene.ps1" build $Scene
