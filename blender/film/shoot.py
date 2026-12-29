"""shoot.py out every [from to] : draws the film's frames one after another in headless Chrome.
out ends in .mp4: every frame goes to ffmpeg; otherwise a folder that gets each `every`th frame as jpg. SOUND=file.wav also writes the sound."""
import sys, os, json, asyncio, base64, subprocess, tempfile, time, urllib.request, shutil, wave, websockets
out, every = sys.argv[1], int(sys.argv[2]); a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; z = int(sys.argv[4]) if len(sys.argv) > 4 else None; port = int(os.environ.get('PORT', 9341)); prof = tempfile.mkdtemp(); W, H = (1920, 1280) if os.environ.get('WIDE') else (1080, 1920)
ch = subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--use-angle=metal', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--mute-audio', '--autoplay-policy=no-user-gesture-required', f'--user-data-dir={prof}', f'--remote-debugging-port={port}', '--remote-allow-origins=*', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
async def main():
    for _ in range(80):
        try: tabs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=1).read()); u = next(t for t in tabs if t['type'] == 'page')['webSocketDebuggerUrl']; break
        except Exception: await asyncio.sleep(.25)
    async with websockets.connect(u, max_size=None) as ws:
        n = 0; wait = {}
        async def reader():
            async for m in ws:
                m = json.loads(m)
                if 'id' in m: wait.pop(m['id']).set_result(m)
                elif m['method'] == 'Runtime.exceptionThrown': e = m['params']['exceptionDetails']; print('EXCEPTION', e.get('exception', {}).get('description', e['text'])[:600], flush=True)
        t = asyncio.create_task(reader())
        async def c(method, **p):
            nonlocal n; n += 1; f = asyncio.get_running_loop().create_future(); wait[n] = f; await ws.send(json.dumps(dict(id=n, method=method, params=p))); return (await asyncio.wait_for(f, 600)).get('result', {})
        async def js(x): r = await c('Runtime.evaluate', expression=x, awaitPromise=True, returnByValue=True); e = r.get('exceptionDetails'); e and print('JS', e.get('exception', {}).get('description', '')[:600], flush=True); return r.get('result', {}).get('value')
        for d in ('Page', 'Runtime'): await c(d + '.enable')
        await c('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=1, mobile=False, screenWidth=max(W, 1600), screenHeight=H); await c('Page.navigate', url='http://127.0.0.1:8742/film/')
        for _ in range(240):
            if await js('!!window.filmReady'): break
            await asyncio.sleep(.25)
        await js('document.fonts.load("268px \'Old Standard TT\'").then(()=>1)'); N = await js('film.n'); print('frames', N, 'seconds', await js('film.len'), json.dumps(await js('film.cuts')), flush=True)
        if os.environ.get('SOUND'): json.dump(await js('({marks: film.marks, last: film.last})'), open(os.environ['SOUND'] + '.json', 'w'))
        if os.environ.get('SOUND'):
            s = base64.b64decode(await js('film.sound()')); w = wave.open(os.environ['SOUND'], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(s); w.close(); print('sound', len(s) / 192000, 's', flush=True)
            if every == 0: t.cancel(); return
        ff = None
        if out.endswith('.mp4'): ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
        else: os.makedirs(out, exist_ok=True)
        t0 = time.time(); late = 0
        for i in range(N if z is None else min(z, N)):
            if i < a and i % 6 and i < a - 40: continue
            r = await js(f'film.frame({i})'); late += r != i
            if i < a or i % every: continue
            b = base64.b64decode((await c('Page.captureScreenshot', format='jpeg', quality=97))['data'])
            if ff: ff.stdin.write(b)
            else: open(f'{out}/{i:04d}.jpg', 'wb').write(b)
            if i % 150 == 0: print(i, round(time.time() - t0), 's', flush=True)
        if ff: ff.stdin.close(); ff.wait()
        print('SHOT', round(time.time() - t0), 's late', late, flush=True); t.cancel()
try: asyncio.run(main())
finally: ch.terminate(); ch.wait(); shutil.rmtree(prof, ignore_errors=True)
