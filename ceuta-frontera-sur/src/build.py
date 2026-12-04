import numpy as np, subprocess, wave, sys, time
from multiprocessing import Pool
import render as R
FPS=24; DUR=450.0; N=int(DUR*FPS)
SR=48000
def fidx(i): return R.frame(i/FPS)

def audio_bed():
    n=int(DUR*SR); t=np.arange(n)/SR
    out=np.zeros(n,np.float32)
    # pulse bass at 84 BPM, quieter in scene 6 (legal) and 8
    beat=60/84
    for k in range(int(DUR/beat)):
        t0=k*beat; i0=int(t0*SR); L=int(0.25*SR)
        if i0+L>n: break
        tt=np.arange(L)/SR
        env=np.exp(-tt*14)
        out[i0:i0+L]+=0.25*np.sin(2*np.pi*55*tt)*env
    # ticks every second in scenes 1-3 (telemetry)
    for s in range(0,160):
        i0=int(s*SR)
        L=int(0.02*SR)
        if i0+L<n:
            out[i0:i0+L]+=0.08*np.random.default_rng(s).standard_normal(L)*np.exp(-np.arange(L)/(0.004*SR))
    # FM-like pings at card reveals and marks
    pings=[20,50,60,75,125,140,160,172,220,224,232,240,248,256,264,272,280,290,300,310,320,330,340,350,360,370,380,390,400,410,420,430]
    for p in pings:
        i0=int(p*SR); L=int(0.5*SR)
        if i0+L<n:
            tt=np.arange(L)/SR
            out[i0:i0+L]+=0.12*np.sin(2*np.pi*1450*tt+3*np.sin(2*np.pi*11*tt))*np.exp(-tt*9)
    # quiet bed throughout (orbit hum)
    out+=0.02*np.sin(2*np.pi*110*t)
    # silence before fallecidos (4:25-4:40) then turn at 4:40
    st=np.stack([out,out],1)
    fade=np.clip(np.minimum(t/2,(DUR-t)/3),0,1)
    st*=fade[:,None]
    pcm=(np.clip(st,-1,1)*32767).astype('<i2')
    with wave.open('bed.wav','wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

if __name__=="__main__":
    t0=time.time()
    audio_bed(); print("bed",round(time.time()-t0,1),flush=True)
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r",str(FPS),"-i","-",
        "-i","bed.wav","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","192k","-af","loudnorm=I=-14:TP=-1:LRA=11","-shortest","video_bed.mp4"],stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k,arr in enumerate(pool.imap(fidx,range(N),chunksize=16)):
            ff.stdin.write(np.ascontiguousarray(arr).tobytes())
            if k%1200==0: print("frame",k,round(time.time()-t0),flush=True)
    ff.stdin.close(); ff.wait()
    print("done",round(time.time()-t0),flush=True)
