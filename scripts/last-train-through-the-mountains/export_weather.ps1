# Encode native-rate inspection excerpts and decode them for review.
param([ValidateSet('bridge','portal','both')][string]$Shot = 'both')
$ErrorActionPreference = 'Stop'
$scene = Split-Path $PSScriptRoot -Leaf
$source = "scenes/$scene/weather-review"
$dest = "renders/$scene/phase-8.4"

function Invoke-ReviewTool([string]$ToolName, [string[]]$Arguments) {
    $options = @('compose','run','--rm','-T','--entrypoint',$ToolName,'post') + $Arguments
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 --exec docker @options
    } else {
        & docker @options
    }
    if ($LASTEXITCODE) { throw "$ToolName failed" }
}

Push-Location "$PSScriptRoot/../.."
try {
    New-Item -ItemType Directory -Force $dest | Out-Null
    foreach ($name in 'bridge','portal') {
        if ($Shot -notin @('both',$name)) { continue }
        $start,$count = if ($name -eq 'bridge') { 565,36 } else { 289,24 }
        $clip = "$dest/$name.mp4"
        if (Test-Path -LiteralPath $clip) { throw "Existing output $clip" }
        for ($f=$start; $f -lt $start+$count; $f++) {
            $png = "$source/weather-{0:D4}.png" -f $f
            if (!(Test-Path -LiteralPath $png)) { throw "Missing $png" }
        }
        Invoke-ReviewTool ffmpeg @('-v','error','-n','-framerate','24','-start_number',$start,
            '-i',"$source/weather-%04d.png",'-frames:v',$count,'-an','-c:v','libx264',
            '-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',$clip)
        $probe = Invoke-ReviewTool ffprobe @('-v','error','-select_streams','v:0','-count_frames',
            '-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames','-of','json',$clip)
        $track = ($probe | ConvertFrom-Json).streams[0]
        if ($track.codec_name -ne 'h264' -or $track.width -ne 576 -or $track.height -ne 324 -or
            $track.avg_frame_rate -ne '24/1' -or [int]$track.nb_read_frames -ne $count) {
            throw "Unexpected format for $clip"
        }
        Invoke-ReviewTool ffmpeg @('-v','error','-n','-i',$clip,'-start_number',$start,"$dest/$name-%04d.png")
        Write-Output "$clip passed ($count frames at 24 fps, 576 x 324)"
    }
} finally {
    Pop-Location
}
