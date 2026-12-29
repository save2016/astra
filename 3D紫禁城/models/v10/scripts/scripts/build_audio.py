import asyncio
import json
import os
import subprocess
import edge_tts

VOICE = "zh-CN-YunyangNeural"
RATE = "-8%"
PITCH = "-2Hz"

OUT_DIR = "/workspace/Qing_Imperial_Palace/audio"
os.makedirs(OUT_DIR, exist_ok=True)

LINES = [
    ("01", "公元一千七百八十年，大清乾隆四十五年，清晨。", "公元 1780 年，大清乾隆四十五年，清晨。"),
    ("02", "越过太和门，一片开阔而宏大的广场豁然展开。", "越过太和门，一片开阔而宏大的广场豁然展开。"),
    ("03", "在广场尽头，太和殿高踞于三层汉白玉台基之上，重檐金顶在晨光中熠熠生辉。", "在广场尽头，太和殿高踞于三层汉白玉台基之上，重檐金顶在晨光中熠熠生辉。"),
    ("04", "每逢皇家大典，文武百官依制列班于此，仰望这座王朝最为庄严的礼制中心。", "每逢皇家大典，文武百官依制列班于此，仰望这座王朝最为庄严的礼制中心。"),
]

def ffprobe_duration(path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())

def fmt_srt_time(sec):
    ms = int(round(sec * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

async def main():
    lead_in = 2.0
    gap = 0.8
    tail = 2.5

    segments = []
    cur = lead_in
    for idx, spoken, subtitle in LINES:
        mp3_path = os.path.join(OUT_DIR, f"line_{idx}.mp3")
        wav_path = os.path.join(OUT_DIR, f"line_{idx}.wav")
        comm = edge_tts.Communicate(spoken, VOICE, rate=RATE, pitch=PITCH)
        await comm.save(mp3_path)
        subprocess.run([
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB:stop_periods=-1:stop_silence=0.1:stop_threshold=-45dB",
            "-ar", "48000", "-ac", "2", wav_path
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dur = ffprobe_duration(wav_path)
        segments.append({
            "idx": idx,
            "wav": wav_path,
            "subtitle": subtitle,
            "start": cur,
            "end": cur + dur,
            "dur": dur,
        })
        cur += dur + gap

    total_dur = cur - gap + tail
    # Round total duration up to nearest 0.5s (multiple of 12 frames at 24fps)
    total_dur = (int(total_dur * 2) + 1) / 2.0

    # Build clean narration track with adelay + amix
    narration_wav = os.path.join(OUT_DIR, "narration_clean.wav")
    inputs = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filter_parts = []
    mix_labels = ["[0:a]"]
    for i, seg in enumerate(segments, start=1):
        inputs.extend(["-i", seg["wav"]])
        delay_ms = int(round(seg["start"] * 1000))
        filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms},volume=1.0[s{i}]")
        mix_labels.append(f"[s{i}]")
    filter_str = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_str, "-map", "[out]", "-ar", "48000", "-ac", "2", narration_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )

    # Generate subtle morning palace breeze ambience (soft filtered pink noise, -34 dB)
    amb_wav = os.path.join(OUT_DIR, "ambience_morning.wav")
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anoisesrc=d=" + f"{total_dur:.3f}" + ":c=pink:r=48000:a=0.015",
        "-af", f"lowpass=f=420,highpass=f=65,tremolo=f=0.18:d=0.35,pan=stereo|c0=c0|c1=c0,afade=t=in:st=0:d=1.5,afade=t=out:st={total_dur-2.0:.3f}:d=2.0",
        "-ar", "48000", "-ac", "2", amb_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Final stereo mix
    mix_wav = os.path.join(OUT_DIR, "preview_mix.wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", narration_wav, "-i", amb_wav,
        "-filter_complex", "[0:a]volume=1.0[v];[1:a]volume=0.55[a];[v][a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", mix_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Write SRT
    srt_path = "/workspace/Qing_Imperial_Palace/preview/taihedian_preview.srt"
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            f.write(f"{i}\n{fmt_srt_time(seg['start'])} --> {fmt_srt_time(seg['end'])}\n{seg['subtitle']}\n\n")

    meta = {
        "total_duration": total_dur,
        "fps": 24,
        "total_frames": int(round(total_dur * 24)),
        "voice": VOICE,
        "segments": segments,
        "srt_path": srt_path,
        "mix_wav": mix_wav,
    }
    with open(os.path.join(OUT_DIR, "audio_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))

asyncio.run(main())
