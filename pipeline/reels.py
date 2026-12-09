import asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright
WEB='/home/claude/rd/web'; OV='/home/claude/rd3/ov'; SRC='/home/claude/rd2/reko_diq_report_v3.mp4'
CSS="""<style>@font-face{font-family:Num;src:url('fonts/inter-bold.woff2');unicode-range:U+0020-007F}
@font-face{font-family:U;src:url('fonts/jameel.woff2')}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;font-family:Num,U;color:#fff;direction:rtl;overflow:hidden}
.h{position:absolute;right:60px;left:60px;top:200px;text-align:right}
.h div{display:inline-block;background:#0b0b0b;font-size:88px;line-height:1.55;padding:0 30px 24px;margin-bottom:14px;clear:both;float:right}
.h div.r{color:#ff4a3d}.h .s{background:#DAB146;color:#111;font-size:40px;padding:2px 22px 14px}
.c{position:absolute;left:70px;right:70px;top:1540px;text-align:center}
.c span{display:inline;background:rgba(0,0,0,.82);font-size:66px;line-height:2.05;padding:6px 22px 18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.end{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 42%,#0f6a48,#0A4D34 55%,#06301f)}
.end img{position:absolute;left:50%;top:40%;width:640px;transform:translate(-50%,-50%)}
.end .a{position:absolute;top:1180px;width:100%;text-align:center;font-size:58px}
.end .b{position:absolute;top:1290px;width:100%;text-align:center;font-size:52px;color:#DAB146;direction:ltr}
.end .l{position:absolute;top:1160px;left:50%;width:600px;height:3px;background:#DAB146;transform:translateX(-50%)}
</style>"""
def head(lines, src):
    h=f'<div class="s">{src}</div>'+''.join(f'<div class="{"r" if i==0 else ""}">{l}</div>' for i,l in enumerate(lines))
    return f'<div class="h">{h}</div>'
def cap(t): return f'<div class="c"><span>{t}</span></div>'
END='<div class="end"><img src="logo_stacked.png"><div class="l"></div><div class="a">مکمل رپورٹ اور مزید خبروں کے لیے</div><div class="b">pakistandiary.pk</div></div>'

R={
 'reel1':{'segs':[(14.5,20.3),(51.5,75.2)],'head':['ریکوڈک پر حملہ','8 ملازمین جاں بحق','7 حملہ آور ہلاک'],
  'caps':[(14.98,16.49,'اور پانچ دسمبر کی رات...'),(16.98,19.9,'یہی ریکوڈک دہشت گردوں کا نشانہ بن گیا'),
   (51.85,54.28,'تقریباً ایک دن تک محاصرہ جاری رہا'),(54.81,57.64,'پھر ایس ایس جی کمانڈوز نے آپریشن مکمل کیا'),
   (58.10,60.75,'حکومت کے مطابق ساتوں حملہ آور مارے گئے'),(61.10,65.24,'اور 1000 سے زیادہ ملازمین کو محفوظ مقام پر پہنچا دیا گیا'),
   (65.93,67.87,'مگر اس کی قیمت بھاری تھی'),(68.49,70.09,'8 ملازمین جان سے گئے'),(70.62,75.1,'5 پاکستانی، 1 آسٹریلوی اور 2 جنوبی افریقی شہری')]},
 'reel2':{'segs':[(75.2,97.5)],'head':['محسن نقوی کا دعویٰ','حملے کے پیچھے "را"','بھارت کا ردِعمل تاحال نہیں'],
  'caps':[(75.67,79.71,'حملے کی ذمہ داری کالعدم بلوچستان لبریشن فرنٹ نے قبول کی'),(80.40,84.9,'وزیرِ داخلہ محسن نقوی کا دعویٰ ہے کہ انٹرسیپٹ کی گئی گفتگو سے ثابت ہوتا ہے'),
   (84.9,89.64,'کہ اس حملے کی منصوبہ بندی بھارتی خفیہ ایجنسی "را" نے کی'),(90.22,93.30,'بھارت ایسے الزامات کی ہمیشہ تردید کرتا آیا ہے'),(93.62,97.4,'اور اس نئے الزام پر اس کا ردِعمل ابھی سامنے نہیں آیا')]},
 'reel3':{'segs':[(97.5,135.3)],'head':['ریکوڈک کیوں اہم ہے؟','1.46 کروڑ ٹن تانبا','2.6 کروڑ اونس سونا'],
  'caps':[(97.99,99.98,'تو ریکوڈک اتنا اہم کیوں ہے؟'),(100.94,104.38,'یہ علاقہ افغانستان اور ایران کی سرحد کے قریب ہے'),
   (104.78,108.4,'بیرک کے تخمینے کے مطابق یہاں 1 کروڑ 46 لاکھ ٹن تانبا'),(108.4,112.58,'اور 2 کروڑ 60 لاکھ اونس سونا موجود ہے'),
   (113.27,116.55,'منصوبے کا آدھا حصہ کینیڈین کمپنی بیرک کا ہے'),(116.97,119.38,'25 فیصد وفاقی سرکاری کمپنیوں کا'),(119.68,122.14,'اور 25 فیصد حکومتِ بلوچستان کا'),
   (122.79,126.31,'پہلی پیداوار 2028 کے آخر تک متوقع تھی'),(127.36,131.64,'اب حملے کے بعد بیرک نے ریکوڈک پر تمام کام معطل کر دیا ہے'),(131.98,135.2,'اور دوبارہ کام شروع کرنے کی کوئی تاریخ نہیں دی')]},
}
SRCLINE='پاکستان ڈائری • 7 دسمبر 2026'
async def render():
    items={'end':END}
    for k,r in R.items():
        items[f'{k}_head']=head(r['head'],SRCLINE)
        for i,c in enumerate(r['caps']): items[f'{k}_c{i}']=cap(c[2])
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":1080,"height":1920})
        for n,h in items.items():
            open(f'{WEB}/_tmp.html','w').write('<!doctype html><html><head><meta charset="utf-8">'+CSS+'</head><body>'+h+'</body></html>')
            await pg.goto(f'http://localhost:8766/_tmp.html?{n}');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{OV}/{n}.png',omit_background=(n!='end'))
        await br.close()
def run(c):
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
def build(k):
    r=R[k]; segs=r['segs']; tmp=f'/home/claude/rd3/{k}'
    # content: trim pieces from source with tiny audio fades, concat
    inp=[];fc='';n=len(segs)
    for i,(a,b) in enumerate(segs):
        inp+=['-ss',str(a),'-t',str(b-a),'-i',SRC]
        d=b-a
        fc+=f'[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={d-0.25}:d=0.25[a{i}];'
    fc+=''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[cv][ca]'
    run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[cv]','-map','[ca]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k',f'{tmp}_c.mp4'])
    total=sum(b-a for a,b in segs)
    def rel(t):
        acc=0
        for a,b in segs:
            if a-0.05<=t<=b+0.05: return acc+max(0,t-a)
            acc+=b-a
        return None
    inp=['-i',f'{tmp}_c.mp4','-loop','1','-i',f'{OV}/{k}_head.png','-loop','1','-i','/home/claude/rd/a/logo_bug.png']
    fc=("[0:v]split[a][b];[a]scale=3414:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.22:saturation=0.8[bg];"
        "[b]scale=1080:608[fg];[bg][fg]overlay=0:880[x0];"
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[hd];[x0][hd]overlay=0:0:shortest=1[x1];"
        "[2:v]scale=300:-1[lg];[x1][lg]overlay=(W-w)/2:70[x2]")
    cur='x2'
    for i,(s,e,_) in enumerate(r['caps']):
        a=rel(s); b=rel(min(e,segs[-1][1])) if rel(e) is not None else total
        if a is None: continue
        inp+=['-loop','1','-i',f'{OV}/{k}_c{i}.png']; j=3+i
        fc+=f";[{j}:v]format=rgba[cp{i}];[{cur}][cp{i}]overlay=0:0:enable='between(t,{a:.2f},{b+0.15:.2f})'[y{i}]"; cur=f'y{i}'
    fc+=f';[{cur}]format=yuv420p[v]'
    run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[v]','-map','0:a','-t',str(total),'-r','25','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',f'{tmp}_v.mp4'])
    # end card 2.6s with soft boom, then concat
    run(['ffmpeg','-y','-v','error','-loop','1','-framerate','25','-t','2.6','-i',f'{OV}/end.png','-i','/home/claude/rd/sfx/boom.wav',
         '-filter_complex',"[0:v]fade=t=in:d=0.3,fade=t=out:st=2.2:d=0.4,format=yuv420p[v];[1:a]volume=-10dB,aformat=channel_layouts=stereo,aresample=48000,apad,atrim=0:2.6[a]",
         '-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-ar','48000',f'{tmp}_e.mp4'])
    run(['ffmpeg','-y','-v','error','-i',f'{tmp}_v.mp4','-i',f'{tmp}_e.mp4','-filter_complex','[0:v]setsar=1[v0];[1:v]setsar=1[v1];[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]',
         '-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart',f'/home/claude/rd3/{k}.mp4'])
    print(k,'done',round(total+2.6,1),flush=True)
if __name__=='__main__':
    if 'render' in sys.argv: asyncio.run(render())
    for k in R:
        if k in sys.argv or 'all' in sys.argv: build(k)
