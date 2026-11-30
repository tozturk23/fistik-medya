import sys, soundfile as sf
from pathlib import Path
from okur.export_web import OnnxSynthesizer
tts = OnnxSynthesizer(Path("/home/claude/okur/release/onnx"))
speed = float(sys.argv[3])
for i, line in enumerate(open(sys.argv[1], encoding="utf-8").read().strip().split("\n")):
    sf.write(f"{sys.argv[2]}_{i}.wav", tts.say(line, speed=speed, seed=i), 48000)
