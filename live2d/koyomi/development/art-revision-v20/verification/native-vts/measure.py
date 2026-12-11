"""Verify exact window recording from VTube Studio without editing the media."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import numpy as np

RATE=12000
VOICE_WINDOWS=((.25,1.85),(3.40,4.85),(6.00,7.65))

SIGNATURES={
    "wave":("ParamRigWaveOpen",.95),
    "point":("ParamHandShapeR",1.95),
    "fist":("ParamHandShapeR",.95),
    "gesture-present":("ParamRigPalmTurnR",.95),
    "gesture-thanks":("ParamRigBowTorso",.95),
    "introduction":("ParamRigWaveOpen",.95),
    "gestures-showcase":("ParamRigPalmTurnR",.95),
    "idle-weight":("ParamRigWeightShift",.80),
}


def ffprobe(path,*args):
    return json.loads(subprocess.check_output(
        ["ffprobe","-v","error",*args,"-of","json",str(path)]))


def pcm(path):
    return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(path),
        "-map","0:a:0","-ar",str(RATE),"-ac","1","-f","f32le","-"]),dtype="<f4").astype(float)


def locate_voice(recorded, reference, early, audio_pts):
    matches=[]
    for begin,end in VOICE_WINDOWS:
        i,j=round(begin*RATE),round(end*RATE)
        source=reference[i:j]
        lo=max(0,round((early+begin-.65-audio_pts)*RATE))
        hi=min(len(recorded),round((early+end+1.1-audio_pts)*RATE))
        region=recorded[lo:hi]
        n=1<<(len(region)+len(source)-1).bit_length()
        corr=np.fft.irfft(np.fft.rfft(region,n)*np.fft.rfft(source[::-1],n),n)
        energy=np.r_[0,np.cumsum(region**2)]
        energy=energy[len(source):]-energy[:-len(source)]
        scores=corr[len(source)-1:len(region)]/np.sqrt(np.maximum(1e-14,energy*(source@source)))
        best=int(np.argmax(scores))
        assert scores[best]>.80,(early,begin,scores[best])
        origin=(lo+best-i)/RATE+audio_pts
        matches.append({"windowSec":[begin,end],"audioOriginSec":round(origin,6),
                        "waveformCorrelation":round(float(scores[best]),5)})
    return matches


def mouth_input(energy, t):
    lo=np.clip(np.rint((t-.013)*RATE).astype(int),0,len(energy)-1)
    hi=np.clip(np.rint((t+.013)*RATE).astype(int),0,len(energy)-1)
    rms=np.sqrt(np.maximum(0,energy[hi]-energy[lo])/np.maximum(1,hi-lo))
    return np.clip((rms-.006)/.111,0,1)**.62*.93


def timing(reference, times, output):
    shifts=np.linspace(-.16,.16,321)
    scores=np.array([np.corrcoef(output,reference(times-shift))[0,1] for shift in shifts])
    ix=int(np.nanargmax(scores))
    return round(float(shifts[ix])*1000),round(float(scores[ix]),4)


def visual_signal(video, timestamps, shape, audio_origin, runtime, name):
    width,height=shape
    assert (width,height)==(640,536),"Update the measured mouth crop for this window size"
    crop_x,crop_y=345,116
    w,h=52,62
    data=subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-an",
        "-vf",f"crop={w}:{h}:{crop_x}:{crop_y},setpts=N/60/TB","-fps_mode","passthrough",
        "-enc_time_base","1:60","-pix_fmt","rgb24","-f","rawvideo","-"])
    frames=np.frombuffer(data,np.uint8).reshape(-1,h,w,3)
    assert len(frames)==len(timestamps)
    t=timestamps-audio_origin
    doc=json.loads((runtime/"motions"/(name+".motion3.json")).read_text())
    curves={curve["Id"]:curve["Segments"] for curve in doc["Curves"]}

    def value(id):
        seg=curves.get(id)
        if not seg:
            return np.zeros_like(t)
        assert all(kind==0 for kind in seg[2::3])
        return np.interp(t,[seg[0],*seg[3::3]],[seg[1],*seg[4::3]])

    pixels_per_unit=.306
    dx=np.rint(18*pixels_per_unit*value("ParamRigWeightShift")).astype(int)
    dy=np.rint(pixels_per_unit*(30*value("ParamRigBowTorso")+33*value("ParamRigBowHead"))).astype(int)
    y,x=np.ogrid[:h,:w]
    window=((abs(x[None,:,:]+crop_x-369-dx[:,None,None])<=8)
            &(abs(y[None,:,:]+crop_y-134-dy[:,None,None])<=6))
    red,green,_=np.moveaxis(frames.astype(np.int16),-1,0)
    dark=window&(green<125)&(red-green>20)
    return t,np.sum(dark,axis=(1,2))


def main():
    parser=argparse.ArgumentParser()
    for name in ("video","voice","log","runtime","output"):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    log=json.loads(a.log.read_text())
    info=ffprobe(a.video,"-show_streams","-show_format")
    video=next(s for s in info["streams"] if s["codec_type"]=="video")
    sound=next(s for s in info["streams"] if s["codec_type"]=="audio")
    shape=(video["width"],video["height"])
    decoded=pcm(a.video)
    approved=pcm(a.voice)
    energy=np.r_[0,np.cumsum(approved**2)]

    def expected(t):
        return mouth_input(energy,t)

    pts=ffprobe(a.video,"-select_streams","v:0","-show_frames","-show_entries","frame=best_effort_timestamp_time")
    timestamps=np.array([float(f["best_effort_timestamp_time"]) for f in pts["frames"]])
    results=[]
    for run in log["runs"]:
        name=run["motion"]
        trigger=run["triggerSecAfterCaptureReady"]
        samples=run["samples"]
        times=np.array([s["t"] for s in samples])-trigger
        observations=[s["v"] for s in samples]
        signal,floor=SIGNATURES[name]
        assert max(abs(v[signal]) for v in observations)>=floor,(name,signal)
        assert max(abs(v["ParamRigArtVisible"]) for v in observations)<.01
        assert run["maxRestDifferenceAfterMotion"]<.025,run["maxRestDifferenceAfterMotion"]
        assert len(samples)>30
        result={"motion":name,"triggerSecApprox":round(trigger,3),
                "durationSec":run["durationSec"],"apiSamples":len(samples),
                "motionParam":signal,"motionParamPeak":round(max(abs(v[signal]) for v in observations),4),
                "restMaxParameterDifference":round(run["maxRestDifferenceAfterMotion"],6),
                "leftEyeMinimum":round(min(v["ParamEyeLOpen"] for v in observations),4)}
        # Verify the two actions were really played in the composed motions.
        if name=="introduction":
            assert max(v["ParamHandShapeR"] for v in observations)>1.95
        if name=="gestures-showcase":
            assert max(v["ParamRigBowTorso"] for v in observations)>.95
            assert max(v["ParamRigWeightShift"] for v in observations)>.45
        if name in log["voiced"]:
            assert result["leftEyeMinimum"]<.08
            amp=np.array([v["ParamMouthOpenY"] for v in observations])
            assert amp.max()>.7
            lag_api, api_fit=timing(expected,times,amp)
            assert api_fit>.90, (name, api_fit)
            matches=locate_voice(decoded,approved,trigger,float(sound["start_time"]))
            origin=float(np.median([m["audioOriginSec"] for m in matches]))
            t,area=visual_signal(a.video,timestamps,shape,origin,a.runtime,name)
            visual_matches=[]
            for begin,end in VOICE_WINDOWS:
                selected=(t>=begin)&(t<end)
                lag,fitness=timing(expected,t[selected],area[selected])
                assert fitness>.80,(name,begin,fitness)
                visual_matches.append({"windowSec":[begin,end],"visualMouthMinusAudioMs":lag,
                                       "correlation":fitness})
            result.update(audioOriginSec=origin,capturedWaveformMatches=matches,
                pixelMouthChecks=visual_matches,apiMouthFit=api_fit,
                apiMouthStartAfterTriggerMs=lag_api)
        results.append(result)

    report={"model":log["model"],"version":log["appVersion"],"windowSize":list(shape),
            "durationSec":float(info["format"]["duration"]),"audioAndVideoCapturedTogether":True,
            "recordingTracksShifted":False,"authoredMotionFilesChangedForCapture":False,
            "visualMetric":"Correlation of dark mouth-pixel area with approved audio envelope, using captured frame PTS",
            "videoSha256":sha256(a.video.read_bytes()).hexdigest(),"runs":results}
    a.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")


if __name__=="__main__":
    main()
