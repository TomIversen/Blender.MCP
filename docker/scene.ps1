param(
    [ValidateSet('build','render','verify')][string]$Action,
    [ValidatePattern('^[a-z0-9]+(-[a-z0-9]+)*$')][string]$Scene,
    [string]$Device = 'CPU',
    [string]$Format = 'Auto',
    [switch]$Resume
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    if ($Resume -and $Format -ne "Frames") { throw "-Resume requires -Format Frames" }
    $Scene = $Scene.ToLowerInvariant()
    $builder = "scripts/$Scene/build_scene.py"
    if (!(Test-Path -LiteralPath $builder -PathType Leaf)) { throw "Unknown scene: $Scene" }
    if ($Scene -in 'compact-home','living-christmas-card','blender-531-mcp-test') {
        throw "$Scene needs Blender 5.3.1. See scripts/README.md."
    }
    $stem = switch ($Scene) {
        'logo-sign' { 'blender-mcp-sign' }
        'room-from-sketch' { 'reading-room' }
        'snow-globe' { 'snow-globe-cabin' }
        default { $Scene }
    }
    $base = "scenes/$Scene/$stem-generated"
    $service = if ($Device -eq 'CUDA') { 'gpu' } else { 'blender' }
    $options = @('compose','run','--rm','-T','--no-deps','--pull','never')
    if ($Action -eq 'build') {
        foreach ($ext in 'blend','png','mp4') {
            if (Test-Path -LiteralPath "$base.$ext") { throw "Output exists: $base.$ext. Move this run before rebuilding." }
        }
        if ($Scene -eq 'the-last-bus-stop') { $options += @('-e','BUS_STOP_ANIMATE=1') }
        $options += @($service,'--python',$builder)
    } elseif ($Format -eq 'Frames') {
        if (!(Test-Path -LiteralPath "$base.blend")) { throw "Run build.ps1 $Scene first." }
        $mode = if ($Resume) { 'resume' } else { 'start' }
        $options += @($service,"$base.blend",'--python','docker/render_frames.py','--',$Device.ToUpperInvariant(),$mode)
    } else {
        if (!(Test-Path -LiteralPath "$base.blend")) { throw "Run build.ps1 $Scene first." }
        $options += @($service,"$base.blend")
        if ($Action -eq 'verify' -and (Test-Path -LiteralPath "scripts/$Scene/check_race.py")) {
            $options += @('--python',"scripts/$Scene/check_race.py")
        }
        $options += @('--python','docker/media.py','--',$Action,$Format.ToLowerInvariant(),$Device.ToUpperInvariant())
    }
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 -- docker @options
    } else {
        & docker @options
    }
    if ($LASTEXITCODE -ne 0) { throw "Docker $Action failed for $Scene (exit $LASTEXITCODE)." }
    if (!(Test-Path -LiteralPath "$base.blend")) { throw "Missing project: $base.blend" }
    Write-Host "$Action completed in $PWD/scenes/$Scene"
} finally {
    Pop-Location
}
