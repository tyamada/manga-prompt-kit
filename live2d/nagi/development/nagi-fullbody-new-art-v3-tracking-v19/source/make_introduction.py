"""Render the v19 introduction with its four original motions and VOICEVOX audio."""
import argparse
import io
import json
import math
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from verify_v19 import previous, keys, read

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "runtime"
FPS, RATE = 24, 24000
SIZE = (1280, 720)
BG, INK, PAPER = "#162434", "#26374a", "#f4f5f8"
LEAD, VOICE_START = .52, .24
VOICE_SOURCE = ROOT.parent / "voice-audition/narration-v2.txt"
APPROVED_QUERY = ROOT.parent / "nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json"
# Break the approved narration at its phrase boundaries for readable subtitles.
INTRO_CUES = (
    (0, "ためし部の、瀬尾凪です。"),
    (2.58, "部では、試したことを記録しています。"),
    (5.76, "うまくいったところも、引っかかったところも、"),
    (8.96, "あとで見返せるように。"),
    (10.83, "じゃあ、続きを見ていこうか。"),
)
SHOTS = (
    (None, "瀬尾凪", VOICE_SOURCE.read_text(encoding="utf8").strip(), "微笑む"),
    ("wave", "あいさつ", "あいさつでは、右手を上げて、軽く振ります。", "安心して笑う"),
    ("explain", "説明", "説明するときは、手のひらを上に返します。", "少し考える"),
    ("bow", "お礼", "お礼では、頭と上半身を軽く下げます。", "微笑む"),
    ("shift", "左右の重心移動", "足をつけたまま、重心を左右に移します。", "微笑む"),
    (None, "表情と視線", "顔の向きに加えて、視線やまばたきも動かせます。", "安心して笑う"),
)
VOWELS = {"a": (1, .18), "i": (.48, .54), "u": (.42, -.4),
          "e": (.77, .38), "o": (.87, -.53), "N": (.13, -.15)}


def api(base, endpoint, params=None, data=None):
    url = base + endpoint + ("?" + urllib.parse.urlencode(params) if params else "")
    request = urllib.request.Request(url)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, data=data, timeout=20) as response:
        return response.read()


def synthesize(base, engine):
    process = None
    try:
        try:
            speakers = json.loads(api(base, "/speakers"))
        except urllib.error.URLError:
            if engine is None:
                raise
            port = str(urllib.parse.urlparse(base).port)
            process = subprocess.Popen([str(engine), "--host", "127.0.0.1", "--port", port],
                                       cwd=engine.parent, creationflags=subprocess.CREATE_NO_WINDOW,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(60):
                try:
                    speakers = json.loads(api(base, "/speakers"))
                    break
                except urllib.error.URLError:
                    if process.poll() is not None:
                        raise RuntimeError("VOICEVOX engine exited at startup")
                    time.sleep(.5)
            else:
                raise RuntimeError("VOICEVOX did not become ready")
        style = next(style["id"] for speaker in speakers if speaker["name"] == "波音リツ"
                     for style in speaker["styles"] if style["name"] == "ノーマル")
        audio = []
        for i, (_, _, caption, _) in enumerate(SHOTS):
            if i == 0:
                query = read(APPROVED_QUERY)
            else:
                query = json.loads(api(base, "/audio_query", {"text": caption, "speaker": style}, b""))
                query.update(speedScale=.97, prePhonemeLength=.08, postPhonemeLength=.14)
            query.update(outputSamplingRate=RATE, outputStereo=False)
            encoded = json.dumps(query, ensure_ascii=False).encode()
            content = api(base, "/synthesis", {"speaker": style}, encoded)
            with wave.open(io.BytesIO(content)) as wav:
                assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, RATE)
                audio.append((query, np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")))
        return audio
    finally:
        if process is not None:
            process.terminate()
            process.wait(timeout=10)


def timeline(audio):
    styles = keys(RUNTIME)
    frames, clips, sound = [], [], []
    for i, ((motion, title, caption, style), (query, signal)) in enumerate(zip(SHOTS, audio, strict=True)):
        animation = read(RUNTIME / f"motions/{motion}.motion3.json") if motion else None
        length = animation["Meta"]["Duration"] if animation else 0
        count = math.ceil(FPS * (max(LEAD + length, VOICE_START + len(signal) / RATE) + .58))
        clips.append((len(frames), count, title, caption))
        block = np.zeros(count * (RATE // FPS), dtype="<i2")
        delay = round(VOICE_START * RATE)
        block[delay:delay + len(signal)] = signal
        sound.append(block)
        schedule = []
        t = query["prePhonemeLength"]
        for phrase in query["accent_phrases"]:
            for mora in phrase["moras"] + ([phrase["pause_mora"]] if phrase["pause_mora"] else []):
                t += (mora["consonant_length"] or 0) / query["speedScale"]
                end = t + mora["vowel_length"] / query["speedScale"]
                schedule.append((t, end, mora["vowel"]))
                t = end
        assert t < len(signal) / RATE + .04
        level = np.sqrt(np.mean(signal.astype(np.float32)**2))
        for j in range(count):
            t = j / FPS
            clock = float(np.clip(t - LEAD, 0, length))
            phase = t * FPS / count
            weight = math.sin(math.pi * phase)**2
            turn = (8 if i in (0, 5) else 3) * weight * math.sin(math.tau * phase)
            blink_times = (1.65, 5.45, 10.71) if i == 0 else (1.00 if motion == "bow" else 1.64,)
            blink = max(math.exp(-.5*((t - at)/.066)**2) for at in blink_times)
            pos = {k: v * min(1, weight * 2) for k, v in styles[style].items()}
            pos.update(ParamAngleX=turn, ParamEyeLOpen=1-.98*blink, ParamEyeROpen=1-.98*blink,
                       ParamEyeBallX=.21*math.sin(math.tau*phase)*weight)
            speech = t - VOICE_START
            j_sample = round(speech * RATE)
            for start, end, vowel in schedule:
                if start <= speech < end and vowel in VOWELS:
                    aperture, form = VOWELS[vowel]
                    chunk = signal[max(0, j_sample-290):j_sample+290].astype(np.float32)
                    rms = np.sqrt(np.mean(chunk**2)) if len(chunk) else 0
                    pos["ParamMouthOpenY"] = min(1, aperture * rms / max(1, level))
                    pos["ParamMouthForm"] = form
                    break
            if animation:
                pos.update({c["Id"]: previous.preview_runtime.sample(c, clock) for c in animation["Curves"]})
            row = previous.row(**pos)
            frames.append(row)
    # All rendering rows use exactly the same parameter order, including optional profile controls.
    columns = dict.fromkeys(key for row in frames for key in row)
    defaults = previous.row()
    normalized = [{k: row.get(k, defaults.get(k, 0)) for k in columns} for row in frames]
    return normalized, clips, np.concatenate(sound)


def layout(title, caption, fonts):
    page = Image.new("RGB", SIZE, BG)
    pen = ImageDraw.Draw(page)
    pen.text((46, 27), "瀬尾凪  /  全身Live2D v19", font=fonts[29], fill="#e4eff4")
    pen.text((1232, 35), "全身原画v3", anchor="ra", font=fonts[20], fill="#a7c1d0")
    pen.line((45, 78, 1235, 78), fill="#496171", width=1)
    pen.rounded_rectangle((46, 96, 506, 606), radius=14, fill=PAPER)
    pen.rounded_rectangle((524, 96, 1234, 606), radius=14, fill=PAPER)
    pen.text((548, 109), title, font=fonts[32], fill=INK)
    pen.text((70, 110), "全身", font=fonts[19], fill="#43596d")
    pen.text((1208, 116), "上半身", anchor="ra", font=fonts[19], fill="#43596d")
    pen.rounded_rectangle((46, 626, 1234, 676), radius=8, fill="#22374a")
    pen.text((640, 651), caption, anchor="mm", font=fonts[26], fill="#f4f8ff")
    pen.text((46, 691), "瀬尾凪 / こまいろ日和  ·  CC BY 4.0", font=fonts[15], fill="#b9cbd7")
    pen.text((1233, 691), "VOICEVOX:波音リツ", anchor="ra", font=fonts[15], fill="#d5e5ed")
    return page


def video(frames, clips, signal, output, scratch):
    wav_path = scratch / "nagi-v19-introduction-voice.wav"
    with wave.open(str(wav_path), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(signal.tobytes())
    font_path = Path("C:/Windows/Fonts/YuGothM.ttc")
    fonts = {s: ImageFont.truetype(str(font_path), s) for s in (15, 19, 20, 26, 29, 32)}
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{SIZE[0]}x{SIZE[1]}", "-r", str(FPS), "-i", "-", "-i", str(wav_path),
               "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
               "-b:a", "128k", "-movflags", "+faststart", str(output)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as ff:
        for offset, count, title, caption in clips:
            captions = INTRO_CUES if offset == 0 else ((0, caption),)
            templates = [(at, layout(title, line, fonts)) for at, line in reversed(captions)]
            for k in range(count):
                speech_time = max(0, k / FPS - VOICE_START)
                template = next(page for at, page in templates if at <= speech_time)
                art = Image.fromarray(frames[offset+k])
                full = art.crop((44, 20, 602, 937)).resize((289, 475), Image.Resampling.LANCZOS)
                detail = art.crop((61, 30, 521, 440)).resize((493, 439), Image.Resampling.LANCZOS)
                page = template.copy()
                page.paste(full, (132, 123))
                page.paste(detail, (633, 153))
                ImageDraw.Draw(page).rectangle((47, 613, 47+int(1186*(offset+k+1)/len(frames)), 615),
                                              fill="#83c7c0")
                ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("FFmpeg failed to encode introduction")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="v19 build directory with RenderComparison.class")
    parser.add_argument("cubism", type=Path, help="Cubism app directory")
    parser.add_argument("--engine", type=Path, help="VOICEVOX Engine executable when it is not running")
    parser.add_argument("--api", default="http://127.0.0.1:50021")
    args = parser.parse_args()
    audio = synthesize(args.api, args.engine)
    rows, clips, sound = timeline(audio)
    for offset, count, title, _ in clips:
        print(f"{offset/FPS:.2f} - {(offset+count)/FPS:.2f} s  {title}", flush=True)
    frames = previous.preview_runtime.render(RUNTIME, rows, args.work, args.work, args.cubism,
                                             "v19-audio-introduction")
    video(frames, clips, sound, ROOT / "preview" / "nagi-v19-introduction-ritsu.mp4", args.work)


if __name__ == "__main__":
    main()
