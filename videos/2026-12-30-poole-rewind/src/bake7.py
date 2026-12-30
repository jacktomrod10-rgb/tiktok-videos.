# tileable sea-surface slopes from a wind-wave spectrum
import numpy as np; from PIL import Image
N=512; r=np.random.default_rng(2); k=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(k,k); K=np.hypot(KX,KY)+1e-6
P=np.where(K>2.5,K**-3.1*np.exp(-(5/K)**2),0)*(.15+np.clip((KX*.85+KY*.52)/K,-1,1)**2)*np.exp(-(K/150)**2)
F=(r.normal(size=(N,N))+1j*r.normal(size=(N,N)))*np.sqrt(P); h=np.fft.ifft2(F).real; h/=h.std()
gx=np.fft.ifft2(1j*KX*np.fft.fft2(h)).real; gy=np.fft.ifft2(1j*KY*np.fft.fft2(h)).real; s=max(gx.std(),gy.std())
Image.fromarray((np.stack([gx/s/6+.5,gy/s/6+.5,h/6+.5],-1).clip(0,1)*255).astype(np.uint8)).save('../3d/data/waves.png')
