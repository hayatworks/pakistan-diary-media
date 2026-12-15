"""Pakistan Diary video engine: photo scenes + staged (animated) text overlays + SFX.
spec.json: {"vo":..., "out":..., "offset":1.0, "scenes":[{"img":path,"fit":"cover|fill","credit":str,"text":urdu fragment for timing,"html":overlay html with data-s=N on staged items,"shade":""|"c"}...]}
"""
import json, os, re, subprocess, sys, asyncio, random, math
W,H=1920,1080
HERE=os.path.dirname(os.path.abspath(__file__))
CSS=open(os.path.join(HERE,'style.css')).read()
def set_vertical():
    global W,H,CSS
    W,H=1080,1920; CSS+=open(os.path.join(HERE,'style_v.css')).read()
def sh(*a): subprocess.run(a,check=True)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def silences(vo):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',vo,'-af','silencedetect=noise=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    return [float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
def timing(S,vo):
    T=dur(vo); sil=silences(vo)
    L=[len(re.sub(r'\[\w+\]','',s['text'])) for s in S]; tot=sum(L); c=0; B=[0.0]
    for l in L[:-1]:
        c+=l; est=c/tot*T
        near=min(sil,key=lambda x:abs(x-est)) if sil else est
        B.append(near if abs(near-est)<2.5 and near>B[-1]+1.5 else est)
    B.append(T); return B
async def render(S,wd):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":W,"height":H})
        for i,s in enumerate(S):
            n=max([int(x) for x in re.findall(r"data-s='?(\d+)",s['html'])]+[0])
            s['nstages']=n+1
            for st in range(n+1):
                doc=f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='shade {s.get('shade','')}'></div>{s['html']}<div class='cr'>{s.get('credit','')}</div><script>document.querySelectorAll('[data-s]').forEach(e=>{{if(+e.dataset.s>{st})e.style.visibility='hidden'}})</script></body></html>"
                hp=f'/home/claude/rd/web/_eng_{abs(hash(wd))}.html'; open(hp,'w').write(doc)
                await pg.goto('file://'+hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(80)
                await pg.screenshot(path=f'{wd}/ov_{i:02d}_{st}.png',omit_background=True)
        await br.close()
def sfx(wd):
    sr=44100
    # typing: random clicks
    sh('ffmpeg','-y','-loglevel','error','-f','lavfi','-i',"aevalsrc='0.5*sin(2*PI*2400*t)*exp(-120*mod(t,0.085))*between(mod(t,0.085),0,0.02)*(0.6+0.4*sin(37*t))':s=44100:d=0.9",'-af','highpass=f=1200,volume=0.6',f'{wd}/type.wav')
    sh('ffmpeg','-y','-loglevel','error','-f','lavfi','-i',"aevalsrc='0.6*sin(2*PI*(880-500*t)*t)*exp(-25*t)':s=44100:d=0.25",f'{wd}/pop.wav')
    sh('ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anoisesrc=c=pink:d=0.7:a=0.5','-af',"bandpass=f=900:w=1200,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.35,volume=0.5",f'{wd}/whoosh.wav')
def build(spec):
    if spec.get('vertical'): set_vertical()
    S=spec['scenes']; wd=spec['work']; os.makedirs(wd,exist_ok=True); D=spec.get('offset',1.0); X=0.4
    B=timing(S,spec['vo'])
    asyncio.run(render(S,wd)); sfx(wd)
    starts=[0]+[b+D for b in B[1:-1]]; ends=[b+D for b in B[1:]]
    events=[]  # (time, sfx)
    segs=[]
    for i,s in enumerate(S):
        d=ends[i]-starts[i]+X; n=s['nstages']
        # stage times: stage0 at 0.25s, then spread over first 55% of scene
        st=[0.25]+[0.25+ (k)*min(1.2,(d*0.55)/max(1,n-1)) for k in range(1,n)]
        img=s['img']
        if s.get('fit')=='fill':
            base=f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2[bg];[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/5:0[p]" if W>H else f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:220[p]"
        else:
            base=f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[p]"
        fc=base+f";[p]scale=w='{W}*(1+0.06*t/{d:.2f})':h=-2:eval=frame,crop={W}:{H},setsar=1[z0]"
        ins=['-loop','1','-framerate','25','-i',img]
        prev='[z0]'
        for k in range(n):
            ins+=['-loop','1','-framerate','25','-i',f'{wd}/ov_{i:02d}_{k}.png']
            t0=st[k]
            # slide up 30px + fade in over 0.35s
            fc+=f";[{k+1}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.35:alpha=1[o{k}];{prev}[o{k}]overlay=x=0:y='if(lt(t,{t0:.2f}),30,max(0,30-(t-{t0:.2f})*90))'[z{k+1}]"
            prev=f'[z{k+1}]'
            events.append((starts[i]+t0,'type' if k==0 else 'pop'))
        events.append((starts[i],'whoosh'))
        fc+=f";{prev}format=yuv420p[v]"
        out=f'{wd}/seg_{i:02d}.mp4'
        sh('ffmpeg','-y','-loglevel','error',*ins,'-t',f'{d:.2f}','-filter_complex',fc,'-map','[v]','-c:v','libx264','-preset','veryfast','-crf','19','-r','25',out)
        segs.append(out)
    ec=spec.get('endcard','/home/claude/imf/seg/end.mp4')
    if W<H and not spec.get('endcard'):
        ecv=f'{wd}/end_v.mp4'
        sh('ffmpeg','-y','-loglevel','error','-i',ec,'-filter_complex',f"[0:v]split[a][b];[a]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.15[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,format=yuv420p[v]",'-map','[v]','-an','-c:v','libx264','-preset','veryfast','-crf','19','-r','25',ecv)
        ec=ecv
    segs.append(ec)
    durs=[ends[i]-starts[i] for i in range(len(S))]
    inputs=[];fc=[];prev='[0:v]';off=0
    for f in segs: inputs+=['-i',f]
    for i in range(1,len(segs)):
        off+=durs[i-1]; fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.2f}[v{i}]"); prev=f'[v{i}]'
    sh('ffmpeg','-y','-loglevel','error',*inputs,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','veryfast','-crf','18',f'{wd}/video.mp4')
    total=off+5.2
    # SFX track
    parts=[];fl=[]
    for j,(t,name) in enumerate(events):
        parts+=['-i',f'{wd}/{name}.wav']
        vol={'type':0.35,'pop':0.3,'whoosh':0.45}[name]
        fl.append(f"[{j}:a]adelay={int(t*1000)}|{int(t*1000)},volume={vol}[e{j}]")
    fl.append(''.join(f'[e{j}]' for j in range(len(events)))+f"amix=inputs={len(events)}:normalize=0,apad,atrim=0:{total:.2f}[s]")
    sh('ffmpeg','-y','-loglevel','error',*parts,'-filter_complex',';'.join(fl),'-map','[s]','-ac','2','-ar','44100',f'{wd}/sfx.wav')
    # music bed
    sh('ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f"aevalsrc='0.16*sin(2*PI*98*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.11*sin(2*PI*146.83*t)*(0.6+0.4*sin(2*PI*0.07*t+1))+0.09*sin(2*PI*196*t)*(0.5+0.5*sin(2*PI*0.04*t+2))+0.06*sin(2*PI*293.66*t)*(0.5+0.5*sin(2*PI*0.06*t))|0.16*sin(2*PI*98.3*t)*(0.6+0.4*sin(2*PI*0.05*t+0.5))+0.11*sin(2*PI*146.6*t)*(0.6+0.4*sin(2*PI*0.07*t))+0.09*sin(2*PI*196.4*t)*(0.5+0.5*sin(2*PI*0.04*t))+0.06*sin(2*PI*294*t)*(0.5+0.5*sin(2*PI*0.06*t+2))':s=44100:d={total:.2f}",'-f','lavfi','-i',f"anoisesrc=c=pink:a=0.02:d={total:.2f}:r=44100",'-filter_complex',f"[0:a]aecho=0.8:0.7:400|700:0.35|0.25,lowpass=f=1800[p];[1:a]lowpass=f=600,pan=stereo|c0=c0|c1=c0[n];[p][n]amix=inputs=2:normalize=0,afade=t=in:d=3,afade=t=out:st={total-5:.2f}:d=5,volume=0.9",f'{wd}/music.wav')
    sh('ffmpeg','-y','-loglevel','error','-i',f'{wd}/video.mp4','-loop','1','-i','/home/claude/rd/a/logo_bug.png','-loop','1','-i','/home/claude/wm/wm.png','-i',spec['vo'],'-i',f'{wd}/music.wav','-i',f'{wd}/sfx.wav','-filter_complex',
       f"[1:v]scale={300 if W>H else 240}:-1,format=rgba,colorchannelmixer=aa=0.92[lg];[2:v]scale={'iw' if W>H else int(W*0.8)}:-1,format=rgba,colorchannelmixer=aa=0.17[wm];[0:v][lg]overlay=48:44:enable='between(t,0.6,{total-5.5:.2f})'[a];[a][wm]overlay=(W-w)/2:{'(H-h)/2' if W>H else '(H*0.30-h/2)'}:shortest=1,format=yuv420p[v];[3:a]adelay={int(D*1000)}|{int(D*1000)},apad[vo];[vo]asplit[vo1][vo2];[4:a]volume=0.55[m];[m][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];[md][vo2][5:a]amix=inputs=3:normalize=0:duration=first,volume=1.8,alimiter=limit=0.95[a2]",
       '-map','[v]','-map','[a2]','-t',f'{total:.2f}','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','160k','-movflags','+faststart',spec['out'])
    json.dump({'B':B,'starts':starts,'ends':ends,'total':total},open(f'{wd}/timing.json','w'))
    print('done',spec['out'],total)
if __name__=='__main__': build(json.load(open(sys.argv[1])))
