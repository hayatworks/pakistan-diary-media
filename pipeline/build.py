import subprocess, os
D=1.0  # VO offset
B=[0,12.11,23.46,47.82,77.19,87.75,101.25,118.06,125.99,152.61,164.68,181.27,190.74,205.73,220.77,226.77,238.65,250.91,271.0]
names=[f"s{i:02d}" for i in range(18)]
X=0.4
os.makedirs('seg',exist_ok=True)
starts=[0]+[b+D for b in B[1:-1]]
ends=[b+D for b in B[1:]]
for i,n in enumerate(names):
    d=ends[i]-starts[i]+X
    if os.path.exists(f'seg/{n}.mp4'): continue
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-framerate','25','-i',f'sc/{n}.png','-t',f'{d:.2f}',
      '-vf',f"scale=w='1920*(1+0.04*t/{d:.2f})':h=-2:eval=frame,crop=1920:1080,format=yuv420p",
      '-c:v','libx264','-preset','veryfast','-crf','18','-r','25',f'seg/{n}.mp4'],check=True)
# end card
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','25','-i','/home/claude/rd/frames/end/%05d.jpg','-vf','scale=1920:1080,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','seg/end.mp4'],check=True)
# xfade chain
inputs=[];fc=[];prev='[0:v]';off=0
allseg=names+['end']
for n in allseg: inputs+=['-i',f'seg/{n}.mp4']
durs=[ends[i]-starts[i] for i in range(len(names))]
for i in range(1,len(allseg)):
    off+=durs[i-1]
    out=f'[v{i}]'
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.2f}{out}")
    prev=out
subprocess.run(['ffmpeg','-y','-loglevel','error',*inputs,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','veryfast','-crf','18','video.mp4'],check=True)
print('total', off+5.2)
