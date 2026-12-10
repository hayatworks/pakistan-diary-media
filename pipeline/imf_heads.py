import asyncio
from playwright.async_api import async_playwright
H={"h1":("آئی ایم ایف کا پیسہ","3 مرحلوں میں کیسے آتا ہے؟"),"h2":("کل کتنے ڈالر؟","اور شرطیں کیا ہیں؟")}
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":1080,"height":1920})
        for k,(a,b) in H.items():
            html=f"""<html><head><style>@font-face{{font-family:Num;src:url('fonts/inter-bold.woff2');unicode-range:U+0020-007F}}@font-face{{font-family:U;src:url('fonts/jameel.woff2')}}
            body{{margin:0;width:1080px;height:1920px;background:transparent;font-family:Num,U}}
            .t{{position:absolute;top:250px;left:60px;right:60px;text-align:center;direction:rtl}}
            .a{{display:inline-block;background:#DAB146;color:#111;font-size:84px;padding:0 40px 20px;border-radius:12px;line-height:1.7}}
            .b{{display:inline-block;margin-top:26px;background:rgba(6,40,28,.92);color:#fff;font-size:78px;padding:0 40px 22px;border-radius:12px;line-height:1.7}}
            .f{{position:absolute;bottom:260px;left:0;right:0;text-align:center;direction:rtl;font-size:54px;color:#fff}}
            .f b{{color:#DAB146;font-weight:400}}</style></head><body><div class='t'><div class='a'>{a}</div><br><div class='b'>{b}</div></div>
            <div class='f'>مکمل رپورٹ: <b>یوٹیوب <bdi dir=ltr>@pakstandiarypk</bdi></b></div></body></html>"""
            open('/home/claude/rd/web/_h.html','w').write(html)
            await pg.goto("file:///home/claude/rd/web/_h.html");await pg.evaluate("document.fonts.ready");await pg.wait_for_timeout(150)
            await pg.screenshot(path=f"/home/claude/imf/{k}.png",omit_background=True)
        await br.close()
asyncio.run(main())
