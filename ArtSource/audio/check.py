"""python check.py -- [stats|spec name...]"""
import sys,os,wave,zlib,struct; import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lib import OUT,SR
def load(n):
    with wave.open(os.path.join(OUT,n+'.wav')) as w: return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).T/32768.,w.getframerate(),w.getsampwidth()
v=lambda s,k:[f'{s}_{i}' for i in range(1,k+1)]
LOOPS='l0_amb l1_amb l2_amb menu_music chase_music lamp_buzz breaker_hum noclip_hum steam_loop generator_loop elevator_loop heartbeat_loop breath_tired_loop whisper_loop bacteria_idle_loop smiler_loop moth_loop'.split()
ONE=v('step_carpet',6)+v('step_concrete',6)+v('step_wet',6)+v('step_metal',4)+'land jump_cloth flashlight_on flashlight_off pickup drink battery_insert bandage glowstick_crack throw door_open door_locked door_close keypad_press keypad_ok keypad_fail fuse_insert breaker_on valve_turn generator_start elevator_ding crate_open lights_out lights_on'.split()+v('lamp_flicker',3)+['noclip_whoosh']+v('bacteria_howl',3)+['bacteria_attack']+v('hound_growl',3)+v('hound_bark',2)+['hound_attack']+v('skin_mimic',3)+['skin_scream','smiler_attack']+v('faceling_murmur',2)+v('player_hurt',3)+['player_down','player_death','revive']+v('stinger',3)+v('distant',6)+'ping ui_hover ui_click chat_blip objective_done level_intro win lose vhs_static'.split()
a=(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or ['stats']
if a[0]=='stats':
    print(f"{'name':20s} ch  dur   peak   rms   DC(dB) seam/typ  centroid maxjump")
    bad=[]
    for n in LOOPS+ONE:
        if not os.path.exists(os.path.join(OUT,n+'.wav')): bad.append('MISSING '+n); continue
        x,sr,sw=load(n); d=np.diff(x); L=x.shape[1]; pk=20*np.log10(np.abs(x).max()); rms=10*np.log10(np.mean(x*x)); dc=20*np.log10(np.abs(x.mean(1)).max()+1e-9)
        S=np.abs(np.fft.rfft(x.mean(0)))**2; f=np.fft.rfftfreq(L,1/sr); ce=(S*f).sum()/S.sum(); mj=np.abs(d).max()
        lp=n in LOOPS; seam=max(np.abs(x[c,0]-x[c,-1])/np.sqrt(np.mean(d[c]**2)) for c in range(len(x))) if lp else max(np.abs(x[:,0]).max(),np.abs(x[:,-1]).max())
        # level step across the seam (50 ms each side) and 2nd-difference test
        ex=''
        if lp:
            q=np.concatenate([x[:,-2205:],x[:,:2205]],1); dd=np.abs(np.diff(q,2)); ex=f' seam2nd={dd[:,2202:2206].max()/np.sqrt(np.mean(dd**2)):.1f} lvl={10*np.log10(np.mean(q[:,2205:]**2)/np.mean(q[:,:2205]**2)):+.1f}dB'
            if seam>4.5: bad.append(f'SEAM {n}')
            if not -20<=rms<=-13.5: bad.append(f'RMS {n}')
        elif seam>.004: bad.append(f'EDGE {n} {seam:.4f}')
        if sr!=44100 or sw!=2: bad.append('FMT '+n)
        if dc>-60: bad.append(f'DC {n}')
        if pk>-.9: bad.append(f'PEAK {n}')
        print(f"{n:20s} {len(x)} {L/sr:6.2f} {pk:6.1f} {rms:6.1f} {dc:7.0f} {seam:8.4f} {ce:8.0f} {mj:6.3f}{ex}")
    ex=set(p[:-4] for p in os.listdir(OUT) if p.endswith('.wav'))-set(LOOPS+ONE); print('count',len(LOOPS+ONE),'extra',ex,'\nPROBLEMS:',bad or 'none')
else:
    def png(p,im):
        h,w,_=im.shape; raw=b''.join(b'\0'+im[i].tobytes() for i in range(h)); c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
    out=a[1]; rows=[]; names=a[2:]
    for n in names:
        x=load(n)[0].mean(0); W=2048; w=np.hanning(W); PW,PH_=600,220; c=np.linspace(0,max(1,len(x)-1),PW).astype(int); xp=np.pad(x,W)
        F=20*np.log10(np.abs(np.fft.rfft(np.stack([xp[i+W//2:i+W//2+W] for i in c])*w))/W*4+1e-7)
        fr=np.geomspace(40,18000,PH_)[::-1]; im=np.stack([np.interp(fr/SR*W,np.arange(F.shape[1]),r) for r in F],1); im=np.clip((im+95)/80,0,1)
        rgb=np.stack([np.clip(im*2.2-.4,0,1),np.clip(im*2-1,0,1),np.clip(np.where(im<.5,im*1.8,1.6-im*1.6),0,1)],-1)
        wf=np.zeros((50,PW,3)); 
        for k in range(PW): s=x[c[k]:c[k]+max(1,len(x)//PW)]; lo,hi=int(25-s.max()*24),int(25-s.min()*24); wf[max(0,lo):hi+1,k]=(.4,1,.5)
        rows.append(np.concatenate([rgb,wf,np.ones((4,PW,3))]))
    if len(rows)%2: rows.append(np.zeros_like(rows[0]))
    im=np.concatenate([np.concatenate([rows[i],np.ones((len(rows[0]),4,3)),rows[i+1]],1) for i in range(0,len(rows),2)]); png(out,(im*255).astype(np.uint8)); print('order (left-right, top-down):',names,'freq axis log 40..18k')
