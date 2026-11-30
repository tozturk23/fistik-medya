import sys, time
from TTS.utils.synthesizer import Synthesizer
M="/home/claude/tts/tts_models--tr--common-voice--glow-tts"; V="/home/claude/tts/vocoder_models--tr--common-voice--hifigan"
s=Synthesizer(tts_checkpoint=f"{M}/model_file.pth", tts_config_path=f"{M}/config.json", vocoder_checkpoint=f"{V}/model_file.pth", vocoder_config=f"{V}/config.json", use_cuda=False)
def tr_lower(x): return x.replace("I","ı").replace("İ","i").lower()
for i,line in enumerate(open(sys.argv[1], encoding="utf-8").read().strip().split("\n")):
    t=time.time(); w=s.tts(tr_lower(line)); s.save_wav(w, f"{sys.argv[2]}_{i}.wav"); print(i, round(time.time()-t,1), line[:40])
