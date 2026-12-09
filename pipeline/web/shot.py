import asyncio,sys,os,time
from playwright.async_api import async_playwright
# usage: shot.py page hash outdir dur [start_frame end_frame]   or  shot.py page hash test t1,t2
async def main(page,h,out,arg,a=None,b=None,fps=25):
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg=await br.new_page(viewport={"width":1920,"height":1080})
        msgs=[];pg.on("console",lambda m:msgs.append(m.text));pg.on("pageerror",lambda e:msgs.append("ERR "+str(e)))
        await pg.goto(f"http://localhost:8766/{page}#{h}")
        try: await pg.wait_for_function("window.READY===true",timeout=120000)
        except Exception: print("not ready",msgs);raise
        if out=='test':
            for t in [float(x) for x in arg.split(',')]:
                t0=time.time();await pg.evaluate(f"setT({t})");await pg.screenshot(path=f"/tmp/t_{page.split('.')[0]}_{h.replace('&','_').replace('=','')}_{t}.jpg",type="jpeg",quality=85);print('t',t,round(time.time()-t0,2))
        else:
            os.makedirs(out,exist_ok=True);n=int(round(float(arg)*fps));a=int(a or 0);b=int(b or n)
            for i in range(a,min(b,n)):
                fn=f"{out}/{i:05d}.jpg"
                if os.path.exists(fn):continue
                await pg.evaluate(f"setT({i/fps})");await pg.screenshot(path=fn,type="jpeg",quality=93)
            print("done",out,a,b)
        if msgs:print(msgs[:6])
        await br.close()
asyncio.run(main(*sys.argv[1:]))
