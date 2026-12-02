"""Build the film from an edit list: per-shot segments (UI overlay, 4K screen composite, push-in, grain),
joined with the concat filter; voice lines, music and synthesised accents mixed to -15 LUFS; then a master
and a separate delivery encode.

usage: python3 assemble.py EDL.json
Paths inside the EDL are relative to the EDL file. Output goes to <EDL dir>/<"out", default build>/.
See edl.example.json for every field.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(" ".join(cmd)[:400] + "\n" + r.stderr[-2000:])


def main():
    edl_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(edl_path)
    E = json.load(open(edl_path))
    P = lambda p: os.path.join(base, p)
    FPS, T = E["fps"], E["total"]
    OUT = P(E.get("out", "build"))
    os.makedirs(OUT, exist_ok=True)
    fr = lambda t: round(t * FPS)

    # 1. one segment per shot, every one at FPS (generated clips come at 24 fps)
    segs = []
    for s in E["shots"]:
        n = fr(s["out"]) - fr(s["in"])
        out = os.path.join(OUT, f"{s['id']}.mp4")
        segs.append(out)
        big = s.get("plate_4k", False)
        W, H = (3840, 2160) if big else (1920, 1080)
        src = P(s["src"])
        if "speed_src_end" in s:  # play ss..speed_src_end in the shot's length (used for the dawn relight)
            k = (s["out"] - s["in"]) / (s["speed_src_end"] - s["ss"])
            trim = f"trim=start={s['ss']}:end={s['speed_src_end']},setpts=(PTS-STARTPTS)*{k:.5f}"
        else:
            trim = f"trim=start={s['ss']},setpts=PTS-STARTPTS"
        inputs = ["-i", src]
        last = "b"
        if big and "ui" in s:
            # screen insert: composite per frame at 4K with the finger matte, then push in
            comp = os.path.join(OUT, f"comp_{s['id']}.mp4")
            cmd = [sys.executable, "-I", os.path.join(HERE, "compose_screen.py"), src, str(s["ss"]), P(s["ui"]), str(n), comp,
                   "--quad", E["screen"]["quad"], "--fps", str(FPS)]
            if "zone" in E["screen"]:
                cmd += ["--zone", E["screen"]["zone"]]
            run(cmd)
            inputs = ["-i", comp]
            trim = "trim=start=0,setpts=PTS-STARTPTS"
            fc = f"[0:v]{trim},fps={FPS},scale={W}:{H},setsar=1[b]"
        elif "ui" in s:
            # floating layer: RGBA frames over the plate
            inputs += ["-framerate", str(FPS), "-i", os.path.join(P(s["ui"]), "%04d.png")]
            fc = (f"[0:v]{trim},fps={FPS},scale={W}:{H},setsar=1[p];"
                  f"[1:v]format=rgba,tpad=stop_mode=clone:stop_duration=2[u];[p][u]overlay=0:0:shortest=0[b]")
        else:
            fc = f"[0:v]{trim},fps={FPS},scale={W}:{H},setsar=1[b]"
        if "zoom" in s:  # [zoom_from, zoom_to, centre_x, centre_y] in source pixels
            z0, z1, cx, cy = s["zoom"]
            z = f"{z0}+({z1}-{z0})*on/{max(n - 1, 1)}"
            fc += f";[{last}]zoompan=z='{z}':x='{cx}-iw/zoom/2':y='{cy}-ih/zoom/2':d=1:s=1920x1080:fps={FPS}[z]"
            last = "z"
        elif big:
            fc += f";[{last}]scale=1920:1080[z]"
            last = "z"
        # light grain on every segment so the code layers sit in the same texture as the plates
        fc += f";[{last}]noise=alls={E.get('grain', 5)}:allf=t[v]"
        run(["ffmpeg", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "medium",
             "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), "-frames:v", str(n), "-an", out])

    # 2. join with the concat filter (the concat demuxer with -c copy dropped frames)
    video = os.path.join(OUT, "video.mp4")
    cin = sum((["-i", x] for x in segs), [])
    run(["ffmpeg", "-y"] + cin + ["-filter_complex", "".join(f"[{i}:v]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]",
         "-map", "[v]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), video])

    # 3. mix. adelay only shifts timestamps: aresample=async=1:first_pts=0 fills the gap, or the mix comes out short.
    fill = "aresample=async=1:first_pts=0"
    ins, fl, labels = [], [], []
    idx = 0
    for v in E["vo"]:
        ins += ["-i", P(v["file"])]
        a, b = v["src"]
        d = int(v["at"] * 1000)
        fl.append(f"[{idx}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v.get('tempo', 1.0)},aresample=48000,"
                  f"pan=stereo|c0=c0|c1=c0,adelay={d}|{d},{fill}[vo{idx}]")
        idx += 1
    fl.append("".join(f"[vo{i}]" for i in range(idx)) + f"amix=inputs={idx}:normalize=0[vo]")
    labels.append("[vo]")

    m = E["music"]
    ins += ["-i", P(m["file"])]
    md = int(m.get("at", 0) * 1000)
    g, dg = m.get("gain", 0.55), m.get("duck_gain", 0.30)
    vol = f"if(between(t,{m['duck'][0]},{m['duck'][1]}),{dg},{g})" if "duck" in m else str(g)
    fo = m.get("fade_out", 0.9)
    fl.append(f"[{idx}:a]aresample=48000,adelay={md}|{md},{fill},volume='{vol}':eval=frame,afade=t=out:st={T - fo}:d={fo}[mus]")
    labels.append("[mus]")

    # synthesised accents: a sub impact, a soft notification ping, a short click. "at" < 0 counts from the end.
    SFX = {
        "impact": ("0.9*sin(2*PI*(46+30*exp(-6*t))*t)*exp(-3.2*t)", 1.2, ""),
        "ping": ("0.16*(sin(2*PI*1046*t)+0.6*sin(2*PI*1568*t))*exp(-14*t)", 0.35, ""),
        "click": ("0.35*(random(0)-0.5)*exp(-120*t)", 0.08, "highpass=f=2500,"),
    }
    for j, fx in enumerate(E.get("sfx", [])):
        expr, dur, pre = SFX[fx["kind"]]
        at = fx["at"] if fx["at"] >= 0 else T + fx["at"]
        d = int(at * 1000)
        fl.append(f"aevalsrc='{expr}':s=48000:d={dur},{pre}pan=stereo|c0=c0|c1=c0,adelay={d}|{d},{fill}[fx{j}]")
        labels.append(f"[fx{j}]")

    L = E.get("loudness", {"I": -15, "TP": -1, "LRA": 7})
    fl.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=0:{T},"
              f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}[mix]")
    mix = os.path.join(OUT, "mix.wav")
    run(["ffmpeg", "-y"] + ins + ["-filter_complex", ";".join(fl), "-map", "[mix]", "-ar", "48000", mix])

    # 4. master (picture copied, mix swapped in), then a separate delivery encode: grain inflates bitrate
    master = os.path.join(OUT, "film_master.mp4")
    run(["ffmpeg", "-y", "-i", video, "-i", mix, "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "256k", "-t", str(T), master])
    delivery = os.path.join(OUT, "film_delivery.mp4")
    run(["ffmpeg", "-y", "-i", master, "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "18M", "-bufsize", "36M",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", delivery])
    print("ok:", master, delivery)


if __name__ == "__main__":
    main()
