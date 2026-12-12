#!/usr/bin/env python3
"""Build in-game audio bed following SHOTS timeline. Usage: gameaudio.py key out.wav"""
import subprocess, sys
sys.argv_backup = sys.argv
import importlib.util
spec = importlib.util.spec_from_file_location("c3", "/home/claude/build/compose3.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
key, out = sys.argv[1], sys.argv[2]
shots = m.SHOTS[key]; D = m.DUR[key]; fr = lambda t: round(t*30)
import os
tmp="/tmp/ga_"+key; os.makedirs(tmp,exist_ok=True); lst=[]
for k,(t0,(f,ss,cx,hf,fx,yoff,fit,fz)) in enumerate(shots):
    t1 = shots[k+1][0] if k+1 < len(shots) else D
    d = (fr(t1)-fr(t0))/30
    p=f"{tmp}/{k:02d}.wav"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","lavfi","-t",f"{d:.4f}","-i","anullsrc=r=48000:cl=stereo",
        "-ss",str(ss),"-t",f"{d:.4f}","-i",m.F+f+".mp4","-filter_complex",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[g];[0:a][g]amix=inputs=2:duration=first:normalize=0,afade=t=in:d=0.04,afade=t=out:st={max(0,d-0.06):.3f}:d=0.06",
        "-t",f"{d:.4f}",p],check=True)
    lst.append(f"file '{p}'")
open(tmp+"/list.txt","w").write("\n".join(lst))
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",tmp+"/list.txt","-c","copy",out],check=True); print(out)
