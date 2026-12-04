import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1]+'/kokoro-v1.0.onnx', sys.argv[1]+'/voices-v1.0.bin')
lines = [
 "Ants in the kitchen? Mice in the attic? Termites eating away at your biggest investment?",
 "Don't get the run-around.",
 "Have the Brez around!",
 "Since nineteen-eighty, family-owned Brezden Pest Control has protected homes and businesses across San Luis Obispo County.",
 "Voted Best Pest Control in S.L.O. nine years in a row. QualityPro certified. And backed by our one hundred percent satisfaction guarantee.",
 "If pests come back, so do we, free.",
 "Call for your free estimate today: eight oh five, five four four, nine four four six.",
 "Brezden Pest Control. Protecting homes from pests, since nineteen-eighty.",
]
out = sys.argv[2]
for voice in sys.argv[3:]:
    parts=[]
    for t in lines:
        a, sr = k.create(t, voice=voice, speed=1.05, lang="en-us")
        parts += [a, np.zeros(int(sr*0.35), dtype=a.dtype)]
    audio=np.concatenate(parts); sf.write(f"{out}/brezden-30s-{voice}.wav", audio, sr)
    print(voice, round(len(audio)/sr,1), "sec")
