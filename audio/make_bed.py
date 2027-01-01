#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد موسيقى خلفية (bed) من الصفر بـffmpeg — مفيش أي عيّنة أو مادة خارجية.
الخرج: mp3 ستيريو 44.1kHz · 16 ثانية بالظبط · حلقة سلسة (seamless loop).
إعادة التوليد: python3 make_bed.py
"""
import subprocess, os

L, F, W = 16.0, 1.2, 1.2      # طول الحلقة · طول الكروسفيد · طول انتقال الكورد
SR = 44100
TOT = L + F

# D major — تتابع دافي: Dmaj9 → Bm7 → Gmaj7 → A7sus4 (كل كورد ٤ ثواني)
CHORDS = [
    [(146.832, 0.090), (220.000, 0.072), (369.994, 0.052), (329.628, 0.044)],
    [(123.471, 0.090), (184.997, 0.072), (220.000, 0.052), (293.665, 0.044)],
    [( 97.999, 0.098), (146.832, 0.072), (184.997, 0.052), (246.942, 0.044)],
    [(110.000, 0.092), (164.814, 0.072), (195.998, 0.052), (293.665, 0.044)],
]

def build(out="/downloads/bed-ny2027.mp3", tmp="/tmp/bedfull.wav"):
    inputs = []
    for i, notes in enumerate(CHORDS):
        a, b = i * 4.0 - 0.6, i * 4.0 + 4.6
        if i == 0:            a = -1.0
        if i == len(CHORDS)-1: b = TOT + 2.0
        env = (f"if(lt(t,{a}),0,if(lt(t,{a+W}),(t-({a}))/{W},"
               f"if(lt(t,{b-W}),1,if(lt(t,{b}),({b}-t)/{W},0))))")
        sines = "+".join(f"{amp}*sin(2*PI*{f}*t)" for f, amp in notes)
        trem  = "*(0.92+0.08*sin(2*PI*0.125*t))"   # ٨ ثواني — بيقسم الـ١٦ بالتساوي
        inputs += ["-f", "lavfi", "-i",
                   f"aevalsrc='({sines})*({env}){trem}':s={SR}:d={TOT}"]

    chain = ("[0:a][1:a][2:a][3:a]amix=inputs=4:normalize=0[m];"
             "[m]lowpass=f=3000,highpass=f=65,"
             "aecho=0.75:0.8:90|180:0.22|0.12,"
             "loudnorm=I=-20:TP=-3:LRA=8,"
             f"aformat=sample_fmts=s16:sample_rates={SR}:channel_layouts=stereo[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs,
                    "-filter_complex", chain, "-map", "[out]", "-t", str(TOT), tmp], check=True)

    # حلقة سلسة: كروسفيد الذيل مع الرأس، وبعدها الباقي
    loop = (f"[0:a]atrim={L}:{TOT},asetpts=N/SR/TB[b];"
            f"[0:a]atrim=0:{F},asetpts=N/SR/TB[a];"
            f"[0:a]atrim={F}:{L},asetpts=N/SR/TB[r];"
            f"[b][a]acrossfade=d={F}:c1=tri:c2=tri[x];"
            f"[x][r]concat=n=2:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp,
                    "-filter_complex", loop, "-map", "[out]",
                    "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    print(out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    build()
