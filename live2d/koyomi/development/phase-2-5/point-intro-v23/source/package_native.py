"""Add labels, compare corresponding frames, and append the two voiced takes."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc"
CROP = (208, 29, 314, 526)

def packets(path, stream):
    report = subprocess.check_output(["ffprobe","-v","error","-select_streams",stream,
        "-show_packets","-show_data_hash","sha256","-show_entries","packet=pts_time,data_hash",
        "-of","json",str(path)])
    return [{k:row[k] for k in ("pts_time","data_hash")} for row in json.loads(report)["packets"]]

def timestamps(path):
    report = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_frames",
        "-show_entries","frame=best_effort_timestamp_time","-of","json",str(path)])
    return np.array([float(row["best_effort_timestamp_time"]) for row in json.loads(report)["frames"]])

def stills(source, times):
    pts = timestamps(source)
    frames = [int(np.argmin(np.abs(pts-time))) for time in times]
    x,y,w,h = CROP
    selected="+".join(f"eq(n\\,{index})" for index in frames)
    out=subprocess.check_output(["ffmpeg","-v","error","-i",str(source),"-vf",
        f"select={selected},crop={w}:{h}:{x}:{y}:exact=1","-fps_mode","passthrough",
        "-pix_fmt","rgb24","-f","rawvideo","-"])
    unique = sorted(set(frames))
    decoded = np.frombuffer(out,dtype=np.uint8).reshape(len(unique),h,w,3)
    return decoded[[unique.index(index) for index in frames]],pts[frames]

def package(source, base_metrics, new_metrics, output):
    output.mkdir()
    labels=("修正前","修正後")
    check_times=(4.433,4.450,4.467,4.483,4.500,4.517,4.533,4.550,4.567,4.583)
    card=Image.new("RGB",(2600,1050),"#f9f1ec")
    font=ImageFont.truetype(FONT,21)
    foot=ImageFont.truetype(FONT,15)
    reports=[]
    cameras=[]
    for index,(key,metrics) in enumerate(zip(("before","after"),(base_metrics,new_metrics),strict=True)):
        take=source/key/"take-1"
        raw=take/"native.mp4"
        cameras.append(json.loads((take/"replay.json").read_text())["camera"])
        measure,=json.loads(metrics.read_text())
        start=measure["windows"][1]["voiceOnTimelineSec"]
        preview,actual=stills(raw,np.array(check_times)+start)
        for j,frame in enumerate(preview):
            image=Image.fromarray(frame)
            image.thumbnail((250,466))
            card.paste(image,(260*j+(260-image.width)//2,40+525*index))
            ImageDraw.Draw(card).text((260*j+15,10+525*index),
                f"{labels[index]}　{actual[j]-start:.3f}秒",font=font,fill="#452733")
        banner=Image.new("RGBA",(472,612),(255,250,246,255))
        banner.paste((0,0,0,0),(0,47,472,573))
        draw=ImageDraw.Draw(banner)
        draw.text((16,9),f"小坂こよみ　自己紹介の指立て　{labels[index]}",font=font,fill="#452733")
        draw.text((16,578),"VOICEVOX:春日部つむぎ　｜　映像 CC BY 4.0",font=foot,fill="#452733")
        draw.text((16,596),"音声はVOICEVOX・春日部つむぎの利用規約に従う",font=foot,fill="#452733")
        logo=output/f"{key}-title.png"
        banner.save(logo)
        target=output/f"koyomi-point-intro-v23-vts-{key}-voice-i.mp4"
        x,y,w,h=CROP
        filters=f"[0:v]crop={w}:{h}:{x}:{y}:exact=1,pad=472:612:79:47:color=0xf9f1ec[view];[view][1:v]overlay[out]"
        subprocess.run(["ffmpeg","-v","error","-n","-copyts","-i",str(raw),"-i",str(logo),
            "-filter_complex",filters,"-map","[out]","-map","0:a","-c:v","libx264","-crf","17",
            "-pix_fmt","yuv420p","-c:a","copy","-fps_mode","passthrough","-enc_time_base","1:600",
            "-video_track_timescale","600","-avoid_negative_ts","disabled","-movflags","+faststart",str(target)],check=True)
        before=packets(raw,"a:0")
        after=packets(target,"a:0")
        assert before==after, (key,before[0],after[0])
        assert np.array_equal(timestamps(raw),timestamps(target))
        reports.append({"variant":key,"recordingMetrics":measure,"unchangedVideoPTS":len(timestamps(raw)),
            "unchangedAudioPackets":len(before),"motionFrameTimesSec":(actual-start).round(4).tolist()})
    assert cameras[0]==cameras[1], cameras
    card.save(output/"koyomi-point-intro-v23-native-frames.jpg",quality=94)
    listing=output/"concatenate.txt"
    listing.write_text("file 'koyomi-point-intro-v23-vts-before-voice-i.mp4'\nfile 'koyomi-point-intro-v23-vts-after-voice-i.mp4'\n")
    target=output/"koyomi-point-intro-v23-vts-comparison-voice-i.mp4"
    subprocess.run(["ffmpeg","-v","error","-n","-f","concat","-safe","1","-i",str(listing),
                    "-map","0","-c","copy","-movflags","+faststart",str(target)],check=True)
    joined_audio=packets(target,"a:0")
    joined_video=timestamps(target)
    assert len(joined_audio)==sum(r["unchangedAudioPackets"] for r in reports)
    assert len(joined_video)==sum(r["unchangedVideoPTS"] for r in reports)
    audio_origin,video_origin=0,0
    for report in reports:
        key=report["variant"]
        clip=output/f"koyomi-point-intro-v23-vts-{key}-voice-i.mp4"
        old_audio=packets(clip,"a:0")
        new_audio=joined_audio[audio_origin:audio_origin+len(old_audio)]
        assert [p["data_hash"] for p in old_audio]==[p["data_hash"] for p in new_audio]
        shift=np.array([float(b["pts_time"])-float(a["pts_time"])
                        for a,b in zip(old_audio,new_audio,strict=True)])
        assert np.ptp(shift)<.0001
        origin=timestamps(clip)
        destination=joined_video[video_origin:video_origin+len(origin)]
        vshift=destination-origin
        assert np.ptp(vshift)<.002
        timing_difference=float(np.max(abs(vshift-shift[0])))
        assert timing_difference<.003
        report.update(comparisonVideoStartSec=float(destination[0]),
                      maxMuxRoundingMs=round(timing_difference*1000,3))
        audio_origin+=len(old_audio)
        video_origin+=len(origin)
    (output/"native-verification.json").write_text(json.dumps(
        {"sameCrop":CROP,"camera":cameras[0],"wholeTakesJoined":True,"syncCorrectionApplied":False,"takes":reports},
        ensure_ascii=False,indent=2)+"\n")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("source","base_metrics","new_metrics","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    package(a.source,a.base_metrics,a.new_metrics,a.output)
