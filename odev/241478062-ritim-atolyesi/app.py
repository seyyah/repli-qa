import json
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from router import ROOT, CAT, route

class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime, elapsed=None):
        self.send_response(200)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(data)))
        if elapsed is not None:
            self.send_header("Server-Timing",f"route;dur={elapsed:.3f}")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # The player cancels the previous WAV request when switching clips.
            return

    def do_GET(self):
        if self.path == "/":
            self.send((ROOT/"index.html").read_bytes(),"text/html; charset=utf-8")
        elif self.path == "/catalog.json":
            self.send((ROOT/"catalog.json").read_bytes(),"application/json")
        elif re.fullmatch(r"/media/[a-z]+\.wav",self.path) and self.path[7:-4] in set(CAT)|{"bekle"}:
            self.send((ROOT/self.path[1:]).read_bytes(),"audio/wav")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/route":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length",0))
            if not 0 < size <= 8192:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict) or set(data)!={"question"} or not isinstance(data["question"],str) or len(data["question"])>500:
                return self.send_error(400)
        except (ValueError,UnicodeError):
            return self.send_error(400)
        start = time.perf_counter()
        result = route(data["question"])
        self.send(json.dumps(result,ensure_ascii=False).encode(),"application/json",(time.perf_counter()-start)*1000)

if __name__ == "__main__":
    print("Ritim Atölyesi · http://127.0.0.1:8765",flush=True)
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
