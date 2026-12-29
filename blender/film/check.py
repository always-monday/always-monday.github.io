import subprocess,sys,numpy as np
f=sys.argv[1]; W,H=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.split(',')); w,h=W//10,H//10; p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,h,w).astype(float)/255; top=a[:,:140] if h>w else a[:,:108]; L=top.mean((1,2)); d=np.abs(np.diff(top,axis=0)).mean((1,2)); n=len(L); print('frames',n,'mean luma min %.3f max %.3f'%(L.min(),L.max()))
print('darkest runs (<.05):',end=' '); r=0
for i in range(n+1):
    if i<n and L[i]<.05: r+=1
    else:
        if r: print(f'{(i-r)/30:.2f}s x{r}',end=' ')
        r=0
print(); print('biggest steps:',[(round((i+1)/30,2),round(d[i],3)) for i in np.argsort(-d)[:18]])
# flashes: opposing changes of >=10% of white within a second (linear light)
Y=((top)**2.2); Lm=Y.mean((1,2)); ext=[]; last=Lm[0]; dirn=0; lo=hi=Lm[0]; evt=[]
for i,v in enumerate(Lm):
    hi=max(hi,v); lo=min(lo,v)
    if dirn>=0 and v<hi-.10: evt.append(i); dirn=-1; lo=v; hi=v
    elif dirn<=0 and v>lo+.10: evt.append(i); dirn=1; hi=v; lo=v
print('swings >10%:',[round(e/30,2) for e in evt],'max in any second',max([sum(1 for e in evt if s<=e<s+30) for s in range(n)] or [0]))
