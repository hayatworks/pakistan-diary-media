import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=await b.new_page(viewport={"width":1920,"height":1080})
        await pg.goto('file:///home/claude/rd/web/end.html'); await pg.wait_for_function('window.READY===true')
        for i in range(130):
            await pg.evaluate(f'window.setT({i/25})'); await pg.screenshot(path=f'/home/claude/endf/f{i:03d}.png')
        await b.close()
asyncio.run(m())
