"""Voice the calm script into audio_calm/ (manifest + wavs). Usage: python build_calm.py [af_nicole|af_heart]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from engine import tts
import importlib
script_calm = importlib.import_module(os.environ.get("CALM_SCRIPT", "script_calm"))
VOICE = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
OUT = os.path.join(HERE, "audio_calm_" + VOICE.split("_")[1] + os.environ.get("CALM_SUFFIX", ""))
man = {}
for sc in script_calm.SCENES:
    m = tts.build_scene(sc, os.path.join(OUT, "narration"), voice=VOICE, speed=0.82)
    man[sc["id"]] = m; print(sc["id"], m["duration"], "s")
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
