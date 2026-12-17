param(
    [Parameter(Mandatory,Position=0)][ValidatePattern('^[a-z0-9]+(-[a-z0-9]+)*$')][string]$Scene,
    [ValidateSet('Clean','Miniature','Vintage','HomeMovie','Winter','Cinematic')][string]$Profile='Miniature',
    [ValidateSet('Published','Generated','Frames')][string]$Source='Published',
    [switch]$DiscardFrames,
    [switch]$FogGlow,
    [switch]$Streaks,
    [ValidateRange(0,100)][int]$FogGlowStrength,
    [ValidateRange(0,100)][int]$StreaksStrength,
    [ValidateRange(1,2147483647)][int]$PreviewFrame
)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $Scene=$Scene.ToLowerInvariant()
    $stem = switch ($Scene) {
        'logo-sign' { 'blender-mcp-sign' }
        'snow-globe' { 'snow-globe-cabin' }
        'room-from-sketch' { 'reading-room' }
        default { $Scene }
    }
    $file = switch ($Source) {
        'Published' { "$stem.mp4" }
        'Generated' { "$stem-generated.mp4" }
        'Frames' { "$stem-generated.blend" }
    }
    $path="scenes/$Scene/$file"
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing source: $path" }
    $profileKey = $Profile.ToLowerInvariant()
    $options=@('compose','run','--rm','-T','--pull','never','post',$path,$profileKey)
    if ($DiscardFrames) { $options += '--discard-frames' }
    foreach ($effect in 'FogGlow','Streaks') {
        $strength = $effect + 'Strength'
        if ($PSBoundParameters.ContainsKey($strength)) {
            $options += @("--$($effect.ToLowerInvariant())", [string]$PSBoundParameters[$strength])
        } elseif ($PSBoundParameters[$effect]) {
            $options += "--$($effect.ToLowerInvariant())"
        }
    }
    if ($PreviewFrame) { $options += @('--preview-frame', [string]$PreviewFrame) }
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 -- docker @options
    } else {
        & docker @options
    }
    if ($LASTEXITCODE) { throw "Post-processing failed for $Scene." }
} finally {
    Pop-Location
}
