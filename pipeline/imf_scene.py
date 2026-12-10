import asyncio, json, sys
from playwright.async_api import async_playwright
CSS = """
@font-face{font-family:Num;src:url('fonts/inter-bold.woff2');unicode-range:U+0020-007F,U+00B7,U+2022,U+0024,U+2013}
@font-face{font-family:U;src:url('fonts/jameel.woff2')}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;font-family:Num,U,sans-serif;color:#fff}
body{background:radial-gradient(ellipse at 70% 30%,#12704c 0%,#0A4D34 45%,#05261a 100%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:80px 80px}
.big{position:absolute;left:-120px;bottom:-140px;font-size:520px;color:rgba(255,255,255,.04);font-family:Num;letter-spacing:-10px}
.wrap{position:absolute;right:120px;left:120px;top:110px;direction:rtl}
.tag{display:inline-block;font-size:44px;line-height:1.8;color:#111;background:#DAB146;padding:0 26px 8px;border-radius:6px}
.h{font-size:96px;line-height:1.75;margin-top:10px;text-shadow:0 4px 20px rgba(0,0,0,.5)}
.sub{font-size:52px;line-height:1.8;color:#e7efe9;margin-top:6px}
.rows{margin-top:30px}
.row{display:flex;align-items:center;gap:40px;padding:14px 34px 22px;margin-bottom:18px;background:rgba(0,0,0,.28);border-right:8px solid #DAB146;border-radius:10px}
.row .n{font-size:84px;color:#DAB146;white-space:nowrap;direction:ltr;font-family:Num;min-width:330px;text-align:center}
.row .t{font-size:50px;line-height:1.7}
.row .t small{display:block;font-size:36px;color:#cfe3d8}
.steps{display:flex;gap:40px;margin-top:70px}
.st{flex:1;padding:30px 34px 44px;border-radius:16px;background:rgba(0,0,0,.25);border:3px solid rgba(255,255,255,.12);opacity:.45}
.st.on{opacity:1;background:linear-gradient(180deg,rgba(218,177,70,.25),rgba(0,0,0,.25));border-color:#DAB146;transform:scale(1.04)}
.st .k{font-size:40px;color:#DAB146;line-height:1.8}.st .v{font-size:58px;line-height:1.7}.st .d{font-size:36px;color:#dfe9e3;line-height:1.7;margin-top:8px}
.list{margin-top:34px;font-size:54px;line-height:1.85}
.list div{padding-right:56px;position:relative;margin-bottom:6px}
.list div:before{content:'';position:absolute;right:0;top:46px;width:26px;height:26px;border-radius:50%;background:#DAB146}
.list.red div:before{background:#e04a3a}
.quote{margin-top:50px;font-size:66px;line-height:1.8;padding:30px 60px 46px;border-right:10px solid #DAB146;background:rgba(0,0,0,.28);border-radius:12px}
.src{position:absolute;right:120px;bottom:80px;font-size:34px;color:#cfe3d8;direction:rtl;background:rgba(0,0,0,.3);padding:4px 22px 12px;border-radius:6px}
.src b{color:#DAB146;font-weight:400}
.center{text-align:center;right:0;left:0;top:300px}
.hero{font-size:150px;color:#DAB146;direction:ltr;font-family:Num;line-height:1.3}
"""
async def main(spec):
    S=json.load(open(spec))
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":1920,"height":1080})
        for name,html in S.items():
            doc=f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='grid'></div>{html}</body></html>"
            open('/home/claude/rd/web/_scene.html','w').write(doc)
            await pg.goto("file:///home/claude/rd/web/_scene.html")
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f"/home/claude/imf/sc/{name}.png")
        await br.close()
asyncio.run(main(sys.argv[1]))
