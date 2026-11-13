"""Record the animated retrieval UI (web/index.html) to a GIF over CDP.

Same technique as forge-llm's scripts/record_gif.py: headless Chrome,
``Page.captureScreenshot`` on a timer, identical consecutive frames collapsed
into one longer-held frame, one shared colour palette so the file stays
small without flicker. This repo's own local HTTP server is started and
stopped around the recording, so there's nothing to run by hand first.

First version of this script captured PNG frames at a *requested* 10fps that
was actually ~4fps once websocket + PNG-encode round-trip latency was
counted, badly undersampling the page's 0.4-0.5s CSS transitions and making
the GIF look choppy. Two fixes, both in this file and index.html rather than
reaching for Chrome's virtual-time emulation (tried first; `Page.
captureScreenshot` reliably hangs waiting on a compositor frame that virtual
time never produces once headless=new re-pauses after each budget, a known
rough edge, not a direction worth chasing further here): capture JPEG, which
is the actual bottleneck, not PNG per se, and the page's own transitions are
slowed down (see index.html's TIMING block) so that whatever real fps is
actually achieved still has enough samples per transition to look smooth.

    python scripts/record_gif.py --out docs/assets/demo.gif
"""

from __future__ import annotations

import argparse
import base64
import http.server
import io
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

from PIL import Image
from screenshots import CDP, CHROME_CANDIDATES  # type: ignore[import-not-found]

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve_web_dir(port: int) -> http.server.ThreadingHTTPServer:
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(*a, directory=str(WEB_DIR), **kw)  # noqa: E731
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seconds", type=float, default=24, help="roughly one full 3-query cycle")
    ap.add_argument("--fps", type=float, default=16, help="requested; actual depends on round-trip latency")
    ap.add_argument("--max-width", type=int, default=1040)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out", type=Path, default=Path("docs/assets/demo.gif"))
    ap.add_argument("--port", type=int, default=9335)
    args = ap.parse_args()

    web_port = free_port()
    httpd = serve_web_dir(web_port)

    chrome = next((c for c in CHROME_CANDIDATES if Path(c).exists()), None) or shutil.which("chrome")
    if not chrome:
        sys.exit("Chrome/Chromium not found -- set CHROME_CANDIDATES in scripts/screenshots.py")
    profile = tempfile.mkdtemp(prefix="marja-gif-")
    flags = ["--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
             f"--remote-debugging-port={args.port}", "--remote-allow-origins=*"]
    proc = subprocess.Popen([chrome, *flags, "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{args.port}/json"))
                break
            except OSError:
                time.sleep(0.1)
        cdp = CDP(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"])
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call("Emulation.setDeviceMetricsOverride", width=1200, height=760,
                 deviceScaleFactor=args.scale, mobile=False)
        cdp.call("Page.navigate", url=f"http://127.0.0.1:{web_port}/index.html?gif={time.time_ns()}")

        deadline = time.time() + 30
        while time.time() < deadline:
            r = cdp.call("Runtime.evaluate", expression="document.body.dataset.ready === '1'", returnByValue=True)
            if r.get("result", {}).get("value"):
                break
            time.sleep(0.05)
        else:
            raise SystemExit("page never signalled ready (document.body.dataset.ready)")

        rect = cdp.call("Runtime.evaluate", expression="JSON.stringify("
                        "document.getElementById('stage').getBoundingClientRect())", returnByValue=True)
        box = json.loads(rect["result"]["value"])

        frames: list[Image.Image] = []
        shown_at: list[float] = []
        t_end = time.time() + args.seconds
        while time.time() < t_end:
            shot = cdp.call("Page.captureScreenshot", format="jpeg", quality=92,
                            clip={"x": box["x"], "y": box["y"], "width": box["width"],
                                  "height": box["height"], "scale": 1})
            now = time.time()
            img = Image.open(io.BytesIO(base64.b64decode(shot["data"]))).convert("RGB")
            if img.width > args.max_width:
                img = img.resize((args.max_width, round(img.height * args.max_width / img.width)), Image.LANCZOS)
            if not frames or img.tobytes() != frames[-1].tobytes():
                frames.append(img)
                shown_at.append(now)
            time.sleep(max(0.0, 1 / args.fps - (time.time() - now)))
        print(f"[record_gif] {len(frames)} distinct frames over {args.seconds:.0f}s "
              f"(~{len(frames) / args.seconds:.1f} effective fps)")

        durations = [int((b - a) * 1000) for a, b in zip(shown_at, shown_at[1:])] + [1800]
        palette_src = frames[len(frames) // 2].quantize(colors=96, method=Image.MEDIANCUT)
        quant = [f.quantize(palette=palette_src, dither=Image.NONE) for f in frames]
        args.out.parent.mkdir(parents=True, exist_ok=True)
        quant[0].save(args.out, save_all=True, append_images=quant[1:], duration=durations, loop=0, optimize=True)
        print(f"[record_gif] {len(quant)} frames -> {args.out} ({args.out.stat().st_size / 1e6:.2f} MB)")
        if cdp.console:
            print("[record_gif] console messages:", *cdp.console[:10], sep="\n  ")
    finally:
        proc.terminate()
        shutil.rmtree(profile, ignore_errors=True)
        httpd.shutdown()


if __name__ == "__main__":
    main()
