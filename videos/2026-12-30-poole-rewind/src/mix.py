"""Sound mix: narration + scene effects + ducked music -> mix.wav (48 kHz stereo). python3 mix.py <voice.wav> <snd_dir> <out.wav>"""
import subprocess,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
V,S,O=sys.argv[1:]; SR=48000; T=80.2; N=int(T*SR)
def load(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{S}/{n}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
v,sr=sf.read(V,dtype='float32'); v=v if v.ndim==1 else v[:,0]; v=resample_poly(v,SR//1000,sr//1000).astype(np.float32); vo=np.zeros(N,np.float32); vo[:min(N,len(v))]=v[:N]
vo/=np.sqrt(np.mean(vo[np.abs(vo)>.02]**2))/.125
def rms(x): return np.sqrt(np.mean(x**2)+1e-12)
bus=np.zeros((N,2),np.float32)
# name, start, end, offset in the clip, level (RMS), fade in, fade out
for n,a,b,off,lv,fi,fo in [('sea',0,12.2,0,.028,.3,.8),('ice',11.9,16.2,0,.050,.5,.8),('flood',15.7,19.8,1.0,.060,.4,1.4),('paddle',19.2,25.4,0,.045,.8,.7),('raid',25.3,32.9,2,.055,.6,.9),('ships',32.2,40.9,3,.048,.6,.8),
  ('horses',40.4,47.4,0,.060,.4,.7),('sea',46.9,54.3,12,.032,.6,.7),('camp',53.8,60.0,4,.045,.6,.6),('plane',59.5,63.8,3,.075,.4,.8),('fleet',63.0,67.6,3,.060,.5,.9),('sea',66.9,80.2,8,.030,.7,1.0)]:
    c=load(n); L=int((b-a)*SR); o=int(off*SR); c=c[o:o+L] if len(c)>=o+L else np.resize(c,(o+L,2))[o:o+L]; c=c*(lv/rms(c)); e=np.ones(L,np.float32); i,f=int(fi*SR),int(fo*SR); e[:i]*=np.linspace(0,1,i)**.7; e[-f:]*=np.linspace(1,0,f)**.7; s=int(a*SR); L=min(L,N-s); bus[s:s+L]+=(c*e[:,None])[:L]
w=load('whoosh'); w*=.055/rms(w)
for t in (11.5,15.4,24.5,31.9,39.7,46.7,53.1,59.2,66.7,73.9): s=int(t*SR); L=min(len(w),N-s); bus[s:s+L]+=w[:L]*.8
# duck effects and music under the voice
env=np.convolve(np.abs(vo),np.ones(2400)/2400,'same'); g=np.clip(env/.05,0,1); k=int(.18*SR); g=np.convolve(g,np.hanning(k)/np.hanning(k).sum(),'same')
m=load('music'); m=m[:N] if len(m)>=N else np.pad(m,((0,N-len(m)),(0,0))); m*=.060/rms(m); f=int(.9*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
x=vo[:,None]*1.0+bus*(1-.42*g)[:,None]+m*(1-.45*g)[:,None]
x=np.tanh(x*1.05)*.95; sf.write(O,x,SR,subtype='PCM_16'); print('voice',rms(vo),'fx',rms(bus),'music',rms(m),'peak',np.abs(x).max())
