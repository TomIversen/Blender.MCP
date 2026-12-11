"""Verify the marble, domino cascade, bell animation, and optional MP4."""

import argparse
import runpy
import sys
from pathlib import Path

import aud
import bpy


CUES = runpy.run_path(str(Path(__file__).with_name("synthesize_audio.py")))


def verify(scene, video=None):
    hit = CUES["BALL_HIT"]
    strike = CUES["BELL_FRAME"]
    end = CUES["END_FRAME"]
    fps = CUES["FPS"]
    count = CUES["DOMINO_COUNT"]
    step = CUES["DOMINO_STEP"]
    if (scene.frame_start,scene.frame_end,scene.render.fps,scene.render.fps_base) != (1,end,fps,1.0):
        raise ValueError("The scene does not match the sound-track timing.")

    marble = scene.objects["Marble • striped lacquer ball"]
    bell = scene.objects["Bell • swing pivot"]
    lever = scene.objects["Trigger • hinged lever"]
    dominoes = [scene.objects[f"Domino {i+1:02d} • hinge"] for i in range(count)]
    original = scene.frame_current
    try:
        scene.frame_set(1)
        opening_height = marble.location.z
        if any(abs(domino.rotation_euler.y) > .01 for domino in dominoes):
            raise ValueError("All dominoes should start upright.")
        scene.frame_set(hit)
        gap = (dominoes[0].parent.matrix_world.translation - marble.matrix_world.translation).x - .063
        if opening_height-marble.location.z < 2.7 or not .08 < gap < .135:
            raise ValueError(f"The marble does not reach the first tile: gap {gap:.3f}.")
        for i,domino in enumerate(dominoes):
            frame = hit+i*step
            scene.frame_set(frame)
            if abs(domino.rotation_euler.y) > .025:
                raise ValueError(f"Domino {i+1} starts moving before its cue.")
            scene.frame_set(frame+2)
            if domino.rotation_euler.y < .40:
                raise ValueError(f"Domino {i+1} does not fall after its cue.")
        scene.frame_set(strike-1)
        if abs(bell.rotation_euler.y) > .01:
            raise ValueError("The bell swings before the release.")
        scene.frame_set(strike+3)
        if abs(bell.rotation_euler.y) < .2 or lever.rotation_euler.y < .2:
            raise ValueError("The trigger or bell did not move at the strike.")
        strips = scene.sequence_editor.strips
        if not any(strip.type=="SOUND" and strip.sound.packed_file is not None
                   and strip.frame_final_start==1 and strip.frame_final_end==end+1 for strip in strips):
            raise ValueError("The synchronized sound strip is missing or unpacked.")
        print(f"Verified rolling marble, {count}-tile cascade, bell swing, and packed sound.")
    finally:
        scene.frame_set(original)

    if video is not None:
        path = str(video.resolve())
        clip = bpy.data.movieclips.load(path, check_existing=False)
        if tuple(clip.size) != (600,450) or clip.frame_duration != end or abs(clip.fps-fps) > .001:
            raise ValueError(f"Unexpected video: {tuple(clip.size)}, {clip.frame_duration} frames, {clip.fps:g} fps.")
        track = aud.Sound.file(path)
        sample_rate = int(track.specs[0])
        samples = track.data()
        if len(samples) < (end/fps-.1)*sample_rate:
            raise ValueError("The MP4 audio track is shorter than the animation.")
        bell_start = int((strike-1)/fps*sample_rate)
        early = abs(samples[:int(.25*sample_rate)]).max()
        ring = abs(samples[bell_start:bell_start+int(.18*sample_rate)]).max()
        if early > .02 or ring < .15:
            raise ValueError(f"Unexpected bell audio levels: standby {early:.3f}, strike {ring:.3f}.")
        print(f"MP4 verified. 600 × 450, {end} frames at {fps} fps, audible bell at {((strike-1)/fps):.2f} s.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video",type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    verify(bpy.context.scene,args.video)


if __name__=="__main__":
    main()

