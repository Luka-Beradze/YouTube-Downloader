import json, os, re, sys, time, threading, subprocess as sp, secrets, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
OUT=Path.home()/'Downloads'/'YouTube'
HOST='127.0.0.1:18738'
URL='http://'+HOST
TOKEN=secrets.token_hex(24)
from tools_win import resolve
YT=FF=JS=None
def setup(update=False):
    global YT,FF,JS
    try:
        YT,FF,JS=resolve(lambda msg: state.update(message=msg),update)
        state.update(message='yt-dlp updated' if update else 'Ready for a link',error=False)
    except Exception as e:
        state.update(message=f'Setup failed. Check your connection and click Retry setup. {e}',error=True)
    finally:
        state.update(busy=False,ready=bool(YT))

lock=threading.Lock()
state=dict(ready=False,busy=True,message='Ready for a link',progress=0,title='',error=False)
last=time.monotonic()

def check(link):
    u=urlsplit(link)
    if len(link)>4096 or u.scheme!='https' or u.netloc.lower() not in ('youtu.be','youtube.com','www.youtube.com','m.youtube.com','music.youtube.com') or u.path in ('','/') or any(c.isspace() for c in link):
        raise ValueError('Paste a valid HTTPS YouTube link.')

def command(link,quality,playlist):
    check(link)
    args=[YT,'--ignore-config','--no-update','--no-color','--newline','--encoding','utf-8','--no-overwrites','--windows-filenames','--trim-filenames','160','--ffmpeg-location',str(FF),'--js-runtimes',JS,'--yes-playlist' if playlist else '--no-playlist','-P',str(OUT),'-o','%(title).135B [%(id)s].%(ext)s','--print','before_dl:TITLE %(title)s','--no-simulate','--progress','--progress-template','download:PCT %(progress._percent_str)s %(progress._speed_str)s ETA %(progress._eta_str)s']
    if quality=='mp3':
        args+=['-o','%(title).130B [%(id)s] (audio).%(ext)s','-x','--audio-format','mp3','--audio-quality','0']
    elif quality in ('best','1080','720','480'):
        size='' if quality=='best' else '[height<='+quality+']'
        args+=['-f',f'bv[ext=mp4]{size}+ba[ext=m4a]/b[ext=mp4]{size}/bv{size}+ba/b{size}','--merge-output-format','mp4','--remux-video','mp4']
    else:
        raise ValueError('Invalid format')
    return args+['--',link]

def run(args):
    try:
        OUT.mkdir(parents=True,exist_ok=True)
        error=''
        with sp.Popen(args,stdout=sp.PIPE,stderr=sp.STDOUT,encoding='utf-8',errors='replace',creationflags=sp.CREATE_NO_WINDOW) as proc:
            for line in proc.stdout:
                line=line.strip()
                if line.startswith('TITLE '): state.update(title=line[6:],progress=0)
                elif line.startswith('PCT '):
                    percent=re.search(r'([\d.]+)%',line)
                    state.update(message=line[4:],progress=float(percent[1]) if percent else 0)
                elif 'ERROR:' in line: error=line[:450]
                elif line.startswith(('[Merger]','[ExtractAudio]','[VideoRemuxer]')): state.update(message='Finishing file…')
        if proc.returncode: raise RuntimeError(error or 'Could not complete the request. Check your connection and try again.')
        state.update(message='Saved to Downloads / YouTube',progress=100)
    except Exception as e: state.update(message=str(e),error=True,progress=0)
    finally: state.update(busy=False)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,code=200):
        html=isinstance(data,bytes)
        body=data if html else json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        global last
        if self.headers.get('Host')!=HOST: return self.send({},403)
        if self.path=='/': return self.send((ROOT/'index.html').read_bytes().replace(b'__TOKEN__',TOKEN.encode()))
        if self.path=='/health': return self.send('youtube-downloader-v1')
        if self.path=='/status' and self.headers.get('X-Key')==TOKEN:
            last=time.monotonic()
            return self.send(state.copy())
        self.send({},404)
    def do_POST(self):
        if self.headers.get('Host')!=HOST or self.headers.get('Origin')!=URL or self.headers.get('X-Key')!=TOKEN: return self.send({},403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError('Invalid request')
            data=json.loads(self.rfile.read(n))
            if self.path=='/folder':
                OUT.mkdir(parents=True,exist_ok=True)
                os.startfile(OUT)
                return self.send({})
            update=self.path=='/update'
            if update: args=None
            elif not YT: return self.send(dict(message='Setup is incomplete'),409)
            elif self.path=='/download': args=command(data['url'],data['format'],data['playlist'] is True)
            else: return self.send({},404)
            with lock:
                if state['busy']: return self.send(dict(message='Already running'),409)
                state.update(busy=True,error=False,message='Updating yt-dlp…' if update else 'Reading video details…',title='',progress=0)
                threading.Thread(target=setup if update else run,args=(bool(YT) if update else args,)).start()
            self.send(state.copy())
        except Exception as e: self.send(dict(message=str(e)),400)

if __name__=='__main__':
    os.chdir(ROOT)
    try: server=ThreadingHTTPServer(('127.0.0.1',18738),Handler)
    except OSError:
        try:
            client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            if json.load(client.open(URL+'/health',timeout=3))!='youtube-downloader-v1':
                raise ValueError()
            os.startfile(URL)
        except Exception:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0,'Local port 18738 is busy. Close the other app and retry.','YouTube Downloader',16)
    else:
        server.timeout=2
        threading.Thread(target=setup).start()
        if '--test' not in sys.argv: os.startfile(URL)
        while state['busy'] or time.monotonic()-last<300:
            server.handle_request()
            if state['busy']: last=time.monotonic()
        server.server_close()


