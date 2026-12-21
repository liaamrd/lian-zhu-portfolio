"""Local preview with byte ranges for immediate MP4 seeking."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os, re, sys

class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        self.remaining = None
        path = Path(self.translate_path(self.path))
        match = re.fullmatch(r'bytes=(\d+)-(\d*)', self.headers.get('Range',''))
        if not (match and path.suffix == '.mp4' and path.is_file()):
            return super().send_head()
        size = path.stat().st_size
        start = int(match[1])
        end = min(size-1, int(match[2] or size-1))
        if start > end:
            self.send_error(416)
            return None
        stream = path.open('rb')
        stream.seek(start)
        self.remaining = end-start+1
        self.send_response(206)
        self.send_header('Content-Type','video/mp4')
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length',str(self.remaining))
        self.end_headers()
        return stream

    def copyfile(self, source, output):
        try:
            if self.remaining is None:
                return super().copyfile(source,output)
            while self.remaining:
                chunk = source.read(min(65536,self.remaining))
                if not chunk:
                    break
                output.write(chunk)
                self.remaining -= len(chunk)
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            pass

if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parents[1]/'site')
    ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 4173),Preview).serve_forever()
