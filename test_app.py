import os, sys, tempfile, subprocess, threading, json
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
import app, tools_win

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    tools_win.BIN = root / "tools"
    if "--clean" in sys.argv:
        tools_win.shutil.which = lambda name: None
    app.setup()
    assert app.state["ready"], app.state
    assert tools_win.resolve(print) == (app.YT,app.FF,app.JS)
    app.OUT = root / "out"
    subprocess.run([str(Path(app.FF)/"ffmpeg.exe"),"-loglevel","error","-f","lavfi","-i",
        "color=s=160x90:d=1","-f","lavfi","-i","anullsrc","-shortest",str(root/"sample.mp4")],check=True)
    http = ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root)))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    for fmt in ("best","mp3"):
        args=app.command("https://youtu.be/example",fmt,False)
        args[-1]=f"http://127.0.0.1:{http.server_port}/sample.mp4"
        app.run(args)
        assert not app.state["error"],app.state
    http.shutdown()
    http.server_close()
    assert {p.suffix for p in app.OUT.iterdir() if p.stat().st_size}=={".mp3",".mp4"}
print("MP4 and MP3 passed")
