"""QA a rendered MP4: stream specs, loudness/true peak, and speech-recognition word recall vs. the script."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import mix
from engine.align import norm_words


def main(path, scene_ids):
    from millebornes import script
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                                   capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next(s for s in pr["streams"] if s["codec_type"] == "audio")
    print(f"video: {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']} dur={v['duration']}")
    print(f"audio: {a['codec_name']} {a['sample_rate']} Hz ch={a['channels']} dur={a['duration']}")
    m = mix.measure(path)
    ok = abs(m["lufs"] + 14) <= 1.0 and m["true_peak_dbtp"] <= -1.0 + 0.05
    print(f"loudness: {m} -> {'PASS' if ok else 'FAIL'}")
    from pocketsphinx import Decoder
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    d = Decoder(samprate=16000, loglevel="FATAL")
    d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
    heard = d.hyp().hypstr.split() if d.hyp() else []
    ref = [w for s in script.SCENES if s["id"] in scene_ids for p in s["phrases"] for w in norm_words(p["say"])]
    hs = set(heard)
    recall = sum(1 for w in ref if w in hs) / max(1, len(ref))
    print(f"ASR (PocketSphinx, crude) heard {len(heard)} words; script-word recall {recall:.0%}")
    print("transcript:", " ".join(heard))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
