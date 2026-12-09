import subprocess, os, sys
U = '/mnt/user-data/uploads'
RK = f'{U}/reko_diq_project___site_overview__720p_.mp4'
PIT = f'{U}/aerial-view-of-opencast-mine-pit-in-daytime-2026-10-03-05-08-57-utc.mp4'
TRK = f'{U}/3c796a0e-haul-truck-driving-through-a-desert-mine-2026-10-03-04-25-34-utc.mp4'
FLAG = f'{U}/9781892f-waving-pakistan-flag-with-soldier-and-guard-tower-2026-10-03-06-02-35-utc.mp4'
FIRE = f'{U}/d9d53c1d-aerial-night-approach-isolated-desert-fire-morocco-2026-10-03-15-15-00-utc.mp4'
F = '/home/claude/rd/frames'
OV = '/home/claude/rd2/ov'
OUT = '/home/claude/rd2/seg'
os.makedirs(OUT, exist_ok=True)

DARK = 'eq=brightness=-0.06:saturation=0.85'
DESAT = 'eq=saturation=0.45:contrast=1.05:brightness=-0.03'
# (kind, src, start, dur, extra_filter, [(overlay, t_in, t_out)])
S = [
    ('frames', 'hook', 0, 5.4, '', []),
    ('clip', RK, 11.5, 9.1, '', [('t_rdmc', 0.3, 9.1)]),
    ('clip', FIRE, 0.0, 5.8, DARK, [('t_sym', 0.2, 5.8), ('k_night', 0.3, 5.8)]),
    ('still', f'{OV}/bugti2.png', 0, 4.2, '', []),
    ('frames', 'attack', 105, 27.0, '', []),
    ('clip', FLAG, 0.0, 10.0, '', [('t_file', 0.2, 10), ('k_ssg', 0.3, 4.6), ('stats', 4.0, 10.0)]),
    ('clip', RK, 143.0, 13.7, DARK, [('t_rdmc', 0.2, 13.7), ('loss', 4.4, 13.7)]),
    ('frames', 'claims', 0, 5.2, '', []),
    ('still', f'{OV}/naqvi2.png', 0, 9.4, '', []),
    ('frames', 'claims', 325, 7.7, '', []),
    ('clip', RK, 25.0, 7.0, '', [('t_rdmc', 0.2, 7), ('k_loc', 0.5, 7.0)]),
    ('clip', RK, 101.0, 8.3, DARK, [('t_rdmc', 0.2, 8.3), ('res', 1.0, 8.3)]),
    ('clip', PIT, 0.0, 9.6, DARK, [('t_file', 0.2, 9.6), ('own', 0.5, 9.6)]),
    ('clip', RK, 120.0, 4.4, '', [('t_rdmc', 0.2, 4.4), ('k_2028', 0.4, 4.4)]),
    ('clip', TRK, 0.0, 8.5, DESAT, [('t_file', 0.2, 8.5), ('stamp', 0.6, 8.3)]),
    ('clip', RK, 124.0, 7.4, 'eq=brightness=-0.12:saturation=0.6', [('t_rdmc', 0.2, 7.4), ('quote', 0.2, 7.3)]),
    ('clip', FLAG, 5.5, 4.5, '', [('t_file', 0.2, 4.5), ('k_gov', 0.2, 4.5)]),
    ('frames', 'outro', 0, 11.6, '', []),
    ('frames', 'end', 0, 5.2, '', []),
]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)

FIT = 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=25,setsar=1'
only = set(sys.argv[1:])
for i, (k, src, st, d, ef, ovs) in enumerate(S):
    out = f'{OUT}/s{i:02d}.mp4'
    if only and str(i) not in only and os.path.exists(out): continue
    if k == 'frames':
        inp = ['-framerate', '25', '-start_number', str(st), '-i', f'{F}/{src}/%05d.jpg']
        base = f'[0:v]{FIT}'
    elif k == 'clip':
        inp = ['-ss', str(st), '-i', src]
        base = f'[0:v]{FIT}'
    else:
        inp = ['-loop', '1', '-framerate', '25', '-i', src]
        base = f"[0:v]scale=w='1920*(1+0.03*t/{d})':h=-2:eval=frame,crop=1920:1080,fps=25,setsar=1"
    if ef: base += ',' + ef
    fc = base + ',format=yuv420p[b0]'
    cur = 'b0'
    for j, (name, a, b) in enumerate(ovs):
        inp += ['-loop', '1', '-framerate', '25', '-t', str(d), '-i', f'{OV}/{name}.png']
        n = j + 1
        fo = max(a, b - 0.4)
        fc += f';[{n}:v]format=rgba,fade=t=in:st={a}:d=0.4:alpha=1,fade=t=out:st={fo}:d=0.4:alpha=1[o{n}]'
        fc += f";[{cur}][o{n}]overlay=0:0:enable='between(t,{a},{b})'[c{n}]"
        cur = f'c{n}'
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', fc, '-map', f'[{cur}]', '-t', str(d), '-an',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '25', out]
    run(cmd)
    print('seg', i, k, d, flush=True)

with open(f'{OUT}/list.txt', 'w') as fh:
    for i in range(len(S)): fh.write(f"file 's{i:02d}.mp4'\n")
run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video.mp4'])
print('total', sum(s[3] for s in S))
