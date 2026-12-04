"""v34: for headless runs in a sandbox that can't reach jsDelivr: with THREE_LOCAL set to an unpacked three npm package (the version in room3d_page.THREE)
(node_modules/three after npm ci), the page's three.js requests are answered from it.
The published page still loads three.js from jsDelivr; nothing changes without THREE_LOCAL."""
import functools, http.server, os, pathlib, threading
from room3d_page import THREE


def route(page):
    root = os.environ.get("THREE_LOCAL")
    if not root:
        return
    root = pathlib.Path(root)

    def serve(r):
        f = root / r.request.url[len(THREE):].split("?")[0]
        if f.is_file():
            r.fulfill(path=str(f), content_type="text/javascript")
        else:
            r.fulfill(status=404, body="not in THREE_LOCAL")
    page.route(THREE + "**", serve)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    """N260: the built site on a local port for a headless browser (one helper; it was copied into eight scripts). The server has
    `.base`, its address with a trailing slash; stop it with `.shutdown()`."""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(directory)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    srv.base = f"http://127.0.0.1:{srv.server_address[1]}/"
    return srv
