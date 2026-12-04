import render as R
spans={1:(0,40),2:(40,100),3:(100,160),4:(160,220),5:(220,290),6:(290,350),7:(350,410),8:(410,450)}
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
out=[]; n=1
for sc,(a,b) in spans.items():
    lines=R.SUBS[sc]; step=(b-a)/len(lines)
    for i,l in enumerate(lines):
        s0=a+i*step+0.05; e0=a+(i+1)*step-0.05
        out.append(f"{n}\n{ts(s0)} --> {ts(e0)}\n{l}\n"); n+=1
open("subtitulos_es.srt","w",encoding="utf-8").write("\n".join(out))
print("cues",n-1)
