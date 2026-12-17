"""Grade a cached PNG sequence without opening or modifying the original scene."""
import argparse
import json
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

from sequence import first_missing, metadata, png, sequence

FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror"]
PROFILES = {
    "clean": "null",
    "cinematic": "eq=contrast=1.055:saturation=0.96,colorbalance=bs=.045:rh=.045,vignette=PI/7,noise=c0s=4:c0f=t+u",
    "miniature": (
        "eq=saturation=1.055,colorbalance=bs=.026:rh=.032,format=gbrp,split[base][bright];"
        "[bright]lutrgb=r='max(val-195,0)':g='max(val-195,0)':b='max(val-195,0)',"
        "gblur=sigma=7[halo];[base][halo]blend=all_mode=screen:all_opacity=.19,"
        "format=yuv444p,vignette=PI/10,noise=c0s=5:c0f=t+u"
    ),
    "vintage": "eq=saturation=.79:contrast=.93:brightness=.025,colorbalance=rs=.06:bh=-.08,vignette=PI/6,noise=c0s=11:c0f=t+u",
    # A slightly wandering film gate. Overscan keeps the moving edges out of view.
    "homemovie": (
        "scale=iw+12:ih+8:flags=bicubic,format=yuv444p,"
        "crop=iw-12:ih-8:'6+2.4*sin(5*t)+1.3*sin(13*t)+0.65*sin(53*t)':"
        "'4+1.6*sin(7*t)+0.8*cos(17*t)+0.55*sin(43*t)',"
        "gblur=sigma=0.65:planes=1,gblur=sigma=1.4:planes=6,"
        "eq=saturation=.82:contrast=.92:gamma=1.045:"
        "brightness='0.016+0.013*sin(3.2*t)+0.005*sin(21*t)+0.004*cos(51*t)':eval=frame,"
        "colorbalance=rs=.028:gs=.016:rm=.042:gh=.018:bh=-.095,"
        "vignette=PI/5.4,noise=c0s=14:c0f=t+u:c1s=3:c1f=t+u:c2s=3:c2f=t+u"
    ),
    "winter": "eq=saturation=.97,colorbalance=bs=.06:bm=.025:rh=.032,vignette=PI/10,noise=c0s=3:c0f=t+u",
}


def probe(path):
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-of", "json", "-show_streams", str(path)
    ]))["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    fps = Fraction(video["avg_frame_rate"])
    if fps <= 0 or fps != Fraction(video["r_frame_rate"]):
        raise ValueError("Expected constant frame rate video")
    return dict(size=[video["width"], video["height"]], count=int(video["nb_frames"]),
                fps=str(fps), audio=sum(s["codec_type"] == "audio" for s in streams))


def extract(source, folder):
    info = metadata(folder, probe(source))
    start = first_missing(folder, info)
    if start:
        print(f"Decoding PNGs {start} through {info['count']}")
        subprocess.run(FF + [
            "-y", "-i", str(source), "-map", "0:v:0", "-vf", f"trim=start_frame={start-1}",
            "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-compression_level", "1",
            "-threads", "6", "-atomic_writing", "1", "-start_number", str(start),
            str(folder / "%06d.png")
        ], check=True)
        if first_missing(folder, info):
            raise RuntimeError("Incomplete PNG extraction")
    else:
        print("Reusing verified PNGs")
    return info


def light_filter(width, fogglow=False, streaks=False):
    """Spread only bright colour channels before grading and adding grain."""
    if not (fogglow or streaks):
        return ""
    scale = width / 600
    branches = []
    for strength, kernels in [
        (fogglow, [(3, 3, .56), (11, 11, .42)]),
        (streaks, [(13, .48, .88), (.48, 9, .72)]),
    ]:
        if strength:
            gain = 1 if strength is True else strength / 50
            branches.extend((x*scale, y*scale, opacity, gain) for x,y,opacity in kernels)
    curve = "'clip((val-192)*4.1,0,255)'"
    labels = "".join(f"[seed{i}]" for i in range(len(branches)))
    graph = ("format=gbrp,split[plate0][high];"
             f"[high]lutrgb=r={curve}:g={curve}:b={curve},split={len(branches)}{labels};")
    for i, (x, y, opacity, gain) in enumerate(branches):
        graph += f"[seed{i}]gblur=sigma={x}:sigmaV={y}:steps=2"
        if gain > 1:
            graph += f",lutrgb=r=val*{gain}:g=val*{gain}:b=val*{gain}"
        else:
            opacity *= gain
        graph += (f"[flare{i}];"
                  f"[plate{i}][flare{i}]blend=all_mode=screen:all_opacity={opacity}")
        graph += f"[plate{i+1}];" if i+1 < len(branches) else ","
    return graph


def encode(folder, source, output, info, profile, fogglow=False, streaks=False):
    args = FF + ["-filter_complex_threads", "4", "-framerate", info["fps"],
                 "-start_number", "1", "-i", str(folder / "%06d.png")]
    if info["audio"]:
        args += ["-i", str(source), "-map", "1:a", "-c:a", "copy"]
    effects = light_filter(info["size"][0], fogglow, streaks)
    args += ["-filter_complex", "[0:v]" + effects + PROFILES[profile] + ",format=yuv420p[out]",
             "-map", "[out]", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
             "-movflags", "+faststart", str(output)]
    subprocess.run(args, check=True)
    if probe(output) != info:
        raise RuntimeError(f"Export metadata mismatch: {probe(output)} vs {info}")
    subprocess.run(FF + ["-i", str(output), "-f", "null", "-"], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("profile", choices=PROFILES)
    for effect in ("--fogglow", "--streaks"):
        parser.add_argument(effect, nargs="?", type=int, const=50, default=0, choices=range(101))
    parser.add_argument("--preview-frame", type=int)
    parser.add_argument('--discard-frames', action='store_true')
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    source.relative_to(Path("/workspace/scenes"))
    if args.discard_frames and source.suffix != '.mp4':
        parser.error('Discard applies only to decoded MP4 frames')
    name = source.stem + ("-frames" if source.suffix == ".blend" else "")
    dest = Path("/workspace/renders") / source.parent.name
    dest.mkdir(parents=True, exist_ok=True)
    suffix = "".join(f"-{key}" + (str(value) if value != 50 else "")
                     for key, value in (("fogglow", args.fogglow), ("streaks", args.streaks)) if value)
    frame = args.preview_frame
    if frame is not None and (frame < 1 or args.discard_frames):
        parser.error("Preview requires a positive frame number and retained frames")
    extension = f"-frame{frame}.png" if frame else ".mp4"
    output = dest / f"{name}-{args.profile}{suffix}{extension}"
    if output.exists():
        raise FileExistsError(f"Move the existing output before exporting again: {output}")
    with sequence(source) as folder:
        if source.suffix == ".mp4":
            info = extract(source, folder)
        else:
            info = metadata(folder)
            missing = first_missing(folder, info)
            if missing:
                raise ValueError(f"Missing or corrupt frame {missing}. Resume the PNG render.")
        print("Encoding", args.profile, info)
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            staged = Path(tmp) / ("verified" + output.suffix)
            if frame:
                if frame > info["count"]:
                    parser.error(f"Last frame is {info['count']}")
                effects = light_filter(info["size"][0], args.fogglow, args.streaks)
                graph = f"[0:v]setpts=PTS+{frame-1}," + effects + PROFILES[args.profile] + "[out]"
                subprocess.run(FF + ["-framerate", info["fps"], "-i", str(png(folder, frame)),
                                     "-filter_complex", graph, "-map", "[out]", "-frames:v", "1",
                                     str(staged)], check=True)
            else:
                encode(folder, source, staged, info, args.profile, args.fogglow, args.streaks)
            if output.exists():
                raise FileExistsError(output)
            staged.rename(output)
        print("Verified", output)
        if args.discard_frames:
            for i in range(1, info['count'] + 1):
                png(folder, i).unlink()
            print('Discarded decoded PNGs')


if __name__ == "__main__":
    main()

