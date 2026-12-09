import asyncio,sys,os
from playwright.async_api import async_playwright
async def main(names):
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await br.new_page(viewport={"width":1920,"height":1080})
        os.makedirs('/home/claude/rd2/ov',exist_ok=True)
        for n in names:
            msgs=[];pg.on("pageerror",lambda e:msgs.append(str(e)))
            await pg.goto(f"http://localhost:8766/overlay.html#s={n}&r={n}");await pg.reload()
            await pg.wait_for_function("window.READY===true",timeout=60000)
            await pg.screenshot(path=f"/home/claude/rd2/ov/{n}.png",omit_background=True)
            if msgs:print(n,msgs)
        await br.close()
asyncio.run(main(sys.argv[1:]))
