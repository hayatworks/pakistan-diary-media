# usage: shorts.py config.json  -> {"src":..., "outdir":..., "shorts":[{"name","a","b","h1","h2"}], "thumb":{"img","h1","h2","tag","out"}}
import asyncio,json,sys,subprocess,os
from playwright.async_api import async_playwright
C=json.load(open(sys.argv[1])); W='/home/claude/rd/web'
FONT="@font-face{font-family:Num;src:url('fonts/inter-bold.woff2');unicode-range:U+0020-007F}@font-face{font-family:U;src:url('fonts/jameel.woff2')}"
def head(a,b): return f"""<html><head><style>{FONT}
body{{margin:0;width:1080px;height:1920px;background:transparent;font-family:Num,U}}
.t{{position:absolute;top:250px;left:60px;right:60px;text-align:center;direction:rtl}}
.a{{display:inline-block;background:#DAB146;color:#111;font-size:84px;padding:0 40px 20px;border-radius:12px;line-height:1.7}}
.b{{display:inline-block;margin-top:26px;background:rgba(6,40,28,.92);color:#fff;font-size:72px;padding:0 40px 22px;border-radius:12px;line-height:1.7}}
.f{{position:absolute;bottom:260px;left:0;right:0;text-align:center;direction:rtl;font-size:54px;color:#fff}}
.f b{{color:#DAB146;font-weight:400}}</style></head><body><div class='t'><div class='a'>{a}</div><br><div class='b'>{b}</div></div>
<div class='f'>مکمل رپورٹ: <b>یوٹیوب <bdi dir=ltr>@pakstandiarypk</bdi></b></div></body></html>"""
def thumb(t): return f"""<html><head><style>{FONT}
body{{margin:0;width:1280px;height:720px;font-family:Num,U;overflow:hidden;position:relative}}
.bg{{position:absolute;inset:0;background:url('{t["img"]}') center/cover}}
.g{{position:absolute;inset:0;background:linear-gradient(270deg,rgba(4,30,20,.95) 0%,rgba(4,30,20,.8) 42%,rgba(4,30,20,0) 72%)}}
.x{{position:absolute;right:50px;top:90px;width:700px;text-align:right;direction:rtl}}
.tag{{display:inline-block;background:#c8102e;color:#fff;font-size:40px;padding:0 24px 12px;border-radius:8px;line-height:1.7}}
.a{{color:#fff;font-size:92px;line-height:1.5;margin-top:16px;text-shadow:0 4px 18px #000}}
.b{{display:inline-block;background:#DAB146;color:#111;font-size:60px;padding:0 26px 14px;border-radius:10px;line-height:1.7;margin-top:10px}}
.l{{position:absolute;left:34px;top:30px;height:70px}}</style></head><body><div class='bg'></div><div class='g'></div>
<img class='l' src='logo_bug_big.png' onerror="this.style.display='none'"><div class='x'><div class='tag'>{t["tag"]}</div><div class='a'>{t["h1"]}</div><div class='b'>{t["h2"]}</div></div></body></html>"""
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":1080,"height":1920})
        for s in C['shorts']:
            open(f'{W}/_h.html','w').write(head(s['h1'],s['h2']))
            await pg.goto(f"file://{W}/_h.html");await pg.evaluate("document.fonts.ready");await pg.wait_for_timeout(200)
            await pg.screenshot(path=f"{C['outdir']}/{s['name']}_h.png",omit_background=True)
        if 'thumb' in C:
            pg2=await br.new_page(viewport={"width":1280,"height":720})
            open(f'{W}/_t.html','w').write(thumb(C['thumb']))
            await pg2.goto(f"file://{W}/_t.html");await pg2.evaluate("document.fonts.ready");await pg2.wait_for_timeout(400)
            await pg2.screenshot(path=C['thumb']['out'],type='jpeg',quality=90)
        await br.close()
asyncio.run(main())
for s in C['shorts']:
    a,b=s['a'],s['b'];d=b-a;o=f"{C['outdir']}/{s['name']}.mp4"
    fc=("[0:v]split[v1][v2];[v1]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.12[bg];"
        "[v2]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2+60[m];[m][1:v]overlay=0:0,format=yuv420p,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={d-0.4}:d=0.4[v];[0:a]afade=t=in:d=0.2,afade=t=out:st={d-0.4}:d=0.4[a]")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',str(d),'-i',C['src'],'-loop','1','-t',str(d),'-i',f"{C['outdir']}/{s['name']}_h.png",
        '-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','160k','-r','30','-movflags','+faststart',o],check=True)
    print('short',o,d)
