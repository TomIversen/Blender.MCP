"""Synthesize the Marble Run sound track from the animation's cue frames."""

import math
import random
import struct
import wave


FPS = 24
END_FRAME = 168
BALL_HIT = 101
DOMINO_STEP = 3
DOMINO_COUNT = 13
BELL_FRAME = BALL_HIT + (DOMINO_COUNT-1)*DOMINO_STEP + 5


def write_sound(path):
    rate = 44100
    result = [0.0] * round(END_FRAME*rate/FPS)
    rng = random.Random(97)

    def strike(frame, modes, amount, length, noise=0):
        start = round((frame-1)*rate/FPS)
        for index in range(min(round(length*rate),len(result)-start)):
            t = index/rate
            attack = min(1,t/.0018)
            tone = sum(weight*math.sin(math.tau*freq*t)*math.exp(-decay*t)
                       for freq,weight,decay in modes)
            click = noise*rng.uniform(-1,1)*math.exp(-115*t)
            result[start+index] += amount*attack*(tone+click)

    # Low, soft rail taps become quicker as the marble picks up speed.
    for index,frame in enumerate((14,27,39,50,60,70,79,88,96)):
        strike(frame,((190,.35,33),(685,.12,32),(1090,.09,58)),.035+index*.002,.11,.17)
    for index in range(DOMINO_COUNT):
        detune = rng.uniform(.94,1.08)
        tones = ((440*detune,.38,61),(950*detune,.30,82),(1790*detune,.16,88))
        strike(BALL_HIT+index*DOMINO_STEP+2,tones,.13,.12,.36)
    bell = ((521,.56,2.1),(1045,.28,3.1),(1558,.18,5.5),(2183,.11,7.1),(3134,.055,11))
    strike(BELL_FRAME,bell,.67,1.25,.16)
    strike(BELL_FRAME+10,bell,.18,.64,.06)

    fade = min(len(result),round(.05*rate))
    for index in range(fade):
        result[-fade+index] *= 1-index/fade
    pcm = [round(max(-.96,min(.96,value))*32767) for value in result]
    with wave.open(str(path),"wb") as output:
        output.setparams((1,2,rate,0,"NONE","not compressed"))
        output.writeframes(struct.pack(f"<{len(pcm)}h",*pcm))
