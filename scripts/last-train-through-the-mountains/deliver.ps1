# Render/continue the final sequence without using the eight-sample study preset.
param([switch]$VerifyOnly)
$ErrorActionPreference = 'Stop'
$scene = Split-Path $PSScriptRoot -Leaf
$base = "scenes/$scene/$scene-generated"
$root = "renders/$scene/phase-8.7"

function Invoke-TrainCompose([string[]]$Arguments) {
    $options = @('compose','run','--rm','-T','--pull','never') + $Arguments
    if ($env:OS -eq 'Windows_NT') {
        & wsl.exe -d Ubuntu-24.04 --exec docker @options
    } else {
        & docker @options
    }
    if ($LASTEXITCODE) { throw "Docker command failed ($LASTEXITCODE)" }
}

Push-Location "$PSScriptRoot/../.."
try {
    $project = "$base.blend"
    $movie = "$base.mp4"
    $renderer = "scripts/$scene/render_delivery.py"
    $temp = "$root/delivery.mp4"
    if (!(Test-Path -LiteralPath $project)) { throw "Missing $project" }
    if (!$VerifyOnly) {
        if (Test-Path -LiteralPath $movie) { throw "Existing movie $movie" }
        Invoke-TrainCompose @('-v','./renders:/workspace/renders','gpu',$project,'--python',$renderer)
        if (!(Test-Path -LiteralPath $temp)) {
            Invoke-TrainCompose @('--entrypoint','ffmpeg','post','-v','error','-n','-framerate','24',
                '-start_number','1','-i',"$root/frames/train-%04d.png",'-frames:v','1080','-an',
                '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',$temp)
        }
        $meta = Invoke-TrainCompose @('--entrypoint','ffprobe','post','-v','error','-select_streams','v:0',
            '-count_frames','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames','-of','json',$temp)
        $track = ($meta | ConvertFrom-Json).streams[0]
        if ($track.codec_name -ne 'h264' -or $track.width -ne 1920 -or $track.height -ne 1080 -or
            $track.avg_frame_rate -ne '24/1' -or [int]$track.nb_read_frames -ne 1080) { throw 'Invalid export' }
        Copy-Item -LiteralPath $temp -Destination $movie
    }
    Invoke-TrainCompose @('blender',$project,'--python','scripts/verify_scene.py','--',"$base.png",$movie)
    $frames = @(1,80,144,145,260,288,289,355,480,481,577,672,673,798,816,817,875,960,961,1015,1056,1080)
    $select = ($frames | ForEach-Object { "eq(n\,$($_-1))" }) -join '+'
    New-Item -ItemType Directory -Force "$root/review" | Out-Null
    Invoke-TrainCompose @('--entrypoint','ffmpeg','post','-v','error','-y','-i',$movie,
        '-vf',"select=$select",'-fps_mode','vfr',"$root/review/frame-%03d.png")
    Invoke-TrainCompose @('blender',$project,'--python',"scripts/$scene/verify_delivery.py")
} finally {
    Pop-Location
}
