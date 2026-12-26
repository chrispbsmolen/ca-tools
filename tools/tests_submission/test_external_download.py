#!/usr/bin/env python3
"""external_array downloads: a zip member fetched by ranges (only the directory, the member's header and its
data) and a whole-file fetch from a server without ranges both give the member byte for byte, also when one
run reads several members of the same archive (the sparse copy gets each member's bytes as it is asked for)."""
import http.server, os, sys, tempfile, threading, zipfile, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import external_array as ea


def server(root, ranges):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=root, **k)
        def log_message(self, *a): pass
        def do_GET(self):
            p = os.path.join(root, self.path.lstrip("/")); data = open(p, "rb").read(); rg = self.headers.get("Range")
            if ranges and rg:
                a, b = rg.split("=")[1].split("-"); a = int(a); b = int(b) if b else len(data) - 1
                self.send_response(206); self.send_header("Content-Range", "bytes %d-%d/%d" % (a, b, len(data)))
                self.send_header("Content-Length", str(b - a + 1)); self.end_headers(); self.wfile.write(data[a:b + 1])
            else:
                self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    class S(http.server.ThreadingHTTPServer):
        def handle_error(self, request, client_address):
            if not isinstance(sys.exc_info()[1], (ConnectionResetError, BrokenPipeError)):
                super().handle_error(request, client_address)
    s = S(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def flaky(d, members):
    """a server that fails some requests, or does not state the length of the file"""
    data = open(os.path.join(d, "a.zip"), "rb").read(); fails = 0
    def check(name, ok):
        nonlocal fails
        print("%s: %s" % (name, "PASS" if ok else "FAIL")); fails += not ok
    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        script, seen, ranges = [], [], True
        def log_message(self, *a): pass
        def do_GET(self):
            act = H.script.pop(0) if H.script else "ok"; rg = self.headers.get("Range"); H.seen.append((act, rg))
            self.close_connection = True
            if isinstance(act, int):
                self.send_response(act); self.send_header("Retry-After", "7"); self.send_header("Content-Length", "0"); self.end_headers(); return
            a, b = 0, len(data) - 1
            if rg and H.ranges:
                x, y = rg.split("=")[1].split("-"); a, b = int(x), int(y) if y else b
                if a >= len(data):
                    self.send_response(416); self.send_header("Content-Range", "bytes */%d" % len(data)); self.send_header("Content-Length", "0"); self.end_headers(); return
                self.send_response(206); self.send_header("Content-Range", "bytes %d-%d/%d" % (a, b, len(data)))
            else:
                self.send_response(200)
            body = data[a:b + 1]
            if act == "chunked":
                self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
                self.wfile.write(b"%x\r\n" % len(body) + body + b"\r\n0\r\n\r\n"); return
            if act == "chunked-cut":
                self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
                self.wfile.write(b"%x\r\n" % len(body) + body[:len(body) // 2]); return
            if act != "nolength":
                self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close"); self.end_headers()
            self.wfile.write(body[:len(body) // 2] if act == "cut" else body)
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/a.zip" % s.server_address[1]; path = os.path.join(d, "flaky.zip")
    slept = []; real = ea.time.sleep; ea.time.sleep = slept.append
    def whole(*script):
        H.script, H.seen = list(script), []; del slept[:]; ea._waited[0] = 0
        try:
            ea.fetch_whole(url, path)
        except ea.ExtError as e:
            return e
        return open(path, "rb").read() == data
    try:
        check("refused three times, then sent: whole, after waits, as long as the server asks",
              whole(429, 503, 429) is True and slept == [7, 15, 30])
        check("cut off half way: resumed where it stopped", whole("cut") is True and H.seen[1][1] == "bytes=%d-" % (len(data) // 2))
        check("no length stated: the whole file is recognised", whole("nolength") is True and len(H.seen) == 2)
        check("sent in chunks: whole at once", whole("chunked") is True and len(H.seen) == 1)
        check("chunks cut off: resumed", whole("chunked-cut") is True and len(H.seen) == 2)
        H.ranges = False
        check("cut off by a server without ranges: from the start again", whole("cut") is True and H.seen[1][1] is not None)
        H.ranges = True
        e = whole(*[429] * 50)
        check("refused every time: a fault of the download, not of the array, with the reason",
              isinstance(e, ea.DownloadFault) and "HTTP 429" in str(e) and len(H.seen) == len(ea.WAITS) + 1)
        e = whole(404)
        check("no such file: a failed claim, not tried again", isinstance(e, ea.ExtError) and not isinstance(e, ea.LeftOut) and len(H.seen) == 1)
        ea._ZIP_CACHE.clear(); ea._ZIP_SPARSE.clear(); H.script, H.seen = [429, "ok", 503, "cut"], []; ea._waited[0] = 0
        wd = os.path.join(d, "wf"); os.makedirs(wd)
        with open(ea.download(url + "::arrays/CA_2.txt", wd), "rb") as f:
            ok = f.read() == members["arrays/CA_2.txt"]
        check("a member by ranges, with refusals on the way: byte for byte, no whole download",
              ok and all(r and not r.endswith("-") for _, r in H.seen))
        whole(*[429] * 50); ea._waited[0] = ea.MAX_WAITED; n = len(slept)
        H.script, H.seen = [429] * 50, []
        try: ea.fetch_whole(url, path); ok = False
        except ea.DownloadFault: ok = len(H.seen) == 1 and len(slept) == n
        check("a run that has waited long enough waits no more", ok)
    finally:
        ea.time.sleep = real; ea._waited[0] = 0; ea._ZIP_CACHE.clear(); ea._ZIP_SPARSE.clear(); s.shutdown()
    return fails


def main():
    fails = 0
    with tempfile.TemporaryDirectory() as d:
        rng = random.Random(7); members = {}
        with zipfile.ZipFile(os.path.join(d, "a.zip"), "w", zipfile.ZIP_STORED) as z:
            for i in range(5):
                txt = "\n".join(" ".join(str(rng.randrange(3)) for _ in range(40)) for _ in range(6000)) + "\n"
                members["arrays/CA_%d.txt" % i] = txt.encode(); z.writestr("arrays/CA_%d.txt" % i, txt)
        for ranges in (True, False):
            s = server(d, ranges); url = "http://127.0.0.1:%d/a.zip" % s.server_address[1]
            path = os.path.join(d, "got_%d.zip" % ranges)
            sparse = ea.fetch_member_sparse(url, "arrays/CA_3.txt", path)
            if not sparse: ea.fetch_whole(url, path)
            with zipfile.ZipFile(path) as z: got = z.read("arrays/CA_3.txt")
            ok = got == members["arrays/CA_3.txt"] and sparse == ranges
            print("server %s ranges (%s): member byte for byte: %s" % ("with" if ranges else "without", "member by ranges" if ranges else "whole file", "PASS" if ok else "FAIL"))
            fails += not ok
            ea._ZIP_CACHE.clear(); ea._ZIP_SPARSE.clear()
            ea.check_location = lambda loc, local_root=None: tuple(loc.split("::", 1))
            order = ["arrays/CA_3.txt", "arrays/CA_0.txt", "arrays/CA_4.txt", "arrays/CA_3.txt", "arrays/CA_1.txt"]
            ok = True
            for j, m in enumerate(order):
                wd = os.path.join(d, "w%d_%d" % (ranges, j)); os.makedirs(wd)
                with open(ea.download(url + "::" + m, wd), "rb") as f:
                    ok = ok and f.read() == members[m]
            print("server %s ranges: five members of one zip in one run (the copy reused), each byte for byte: %s"
                  % ("with" if ranges else "without", "PASS" if ok else "FAIL"))
            fails += not ok; s.shutdown()
            ea._ZIP_CACHE.clear(); ea._ZIP_SPARSE.clear()
        fails += flaky(d, members)
        ok = os.path.getsize(os.path.join(d, "a.zip")) > 2 * (1 << 20)
        print("the archive is larger than the 1 MiB tail the range fetch reads first: %s" % ("PASS" if ok else "FAIL"))
        fails += not ok
    print("ALL TESTS PASSED" if not fails else "%d TEST(S) FAILED" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
