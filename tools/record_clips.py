"""Record the two screen clips for the video from the running demo app.

Needs: app on http://127.0.0.1:8000, models on 8080 (fine-tuned) and 8081 (untrained),
`pip install playwright && python -m playwright install chromium`, and ffmpeg on PATH.
Turn Wi-Fi off first so the live panel shows "off · works anyway".

    python tools/record_clips.py            # both clips
    python tools/record_clips.py demo       # only demo.mp4
    python tools/record_clips.py compare    # only compare.mp4

Writes video/public/clips/demo.mp4 (40 s) and compare.mp4 (18 s).
"""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8000/"
OUT = Path(__file__).resolve().parent.parent / "video" / "public" / "clips"
SIZE = {"width": 1920, "height": 1080}
ROOMMATE = "my roommate collapsed and isn't responding, room 214, Hansastr 12"
POWER = "power and wifi out in the whole dorm for 6 hours, phone at 8%, what should i do"


def settle_lane(page, lane, timeout=90_000):
    """Wait until a scoreboard lane shows a final result (not '–', 'thinking…' or 'by hand…')."""
    page.wait_for_function(
        """lane => { const b = document.querySelector(`#board [data-lane="${lane}"] b`);
                     return b && !/^(–|thinking…|by hand…)$/.test(b.textContent.trim()); }""",
        arg=lane, timeout=timeout)


def click_chip(page, text):
    """Click a chip without Playwright scrolling the page to it (the phones must stay in view)."""
    page.locator("#chips button", has_text=text).evaluate("b => b.click()")


def demo(page):
    page.wait_for_timeout(3000)  # live panel fills in: model, GPU, network state
    click_chip(page, ROOMMATE)
    # The German 112 card is added last, after every action and the verdict, and the feed jumps to it.
    page.locator(".device.a .phrases").wait_for(timeout=90_000)
    feed = page.locator(".device.a .feed")
    # Back up to the SOS card while its 5-second cancel countdown is still running.
    feed.evaluate("f => f.scrollTo({ top: 0, behavior: 'smooth' })")
    page.wait_for_timeout(6500)  # countdown runs out: "SOS queued"
    steps = 5
    for i in range(1, steps + 1):
        feed.evaluate(f"f => f.scrollTo({{ top: f.scrollHeight * {i} / {steps}, behavior: 'smooth' }})")
        page.wait_for_timeout(3000)
    page.wait_for_timeout(5000)


def compare(page):
    page.locator('#models button[data-b="compare"]').evaluate("b => b.click()")
    page.wait_for_timeout(2000)
    click_chip(page, POWER)
    for lane in ("a", "b", "m"):
        settle_lane(page, lane)
    page.wait_for_timeout(2500)
    # The untrained lane ends on its 112 card; scroll back to its verdict, which lists every problem.
    page.locator(".device.b .feed").evaluate("""f => { const v = f.querySelector('.verdict');
        if (v) f.scrollTo({ top: f.scrollTop + v.getBoundingClientRect().top - f.getBoundingClientRect().top - 12,
                            behavior: 'smooth' }); }""")
    page.wait_for_timeout(5000)


def record(name, scene, seconds):
    tmp = Path(tempfile.mkdtemp())
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport=SIZE, record_video_dir=str(tmp), record_video_size=SIZE)
        started = time.monotonic()
        page = ctx.new_page()
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(500)
        skip = time.monotonic() - started  # blank frames before the page is drawn
        net = page.locator("#li-net").inner_text()
        scene(page)
        length = time.monotonic() - started - skip
        ctx.close()
        browser.close()
    webm = next(tmp.glob("*.webm"))
    OUT.mkdir(parents=True, exist_ok=True)
    mp4 = OUT / f"{name}.mp4"
    # Fit the scene length: speed up if the run took longer than the slot, hold the last frame if shorter.
    speed = max(1.0, length / seconds)
    # fps must come before tpad: on the variable-rate webm, tpad alone adds no frames.
    vf = f"setpts=(PTS-STARTPTS)/{speed:.4f},fps=30,tpad=stop_mode=clone:stop_duration={seconds},format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{skip:.2f}", "-i", str(webm),
                    "-vf", vf, "-t", str(seconds), "-an", "-c:v", "libx264", "-crf", "18", str(mp4)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{mp4}  scene {length:.1f} s -> {seconds} s (x{speed:.2f})  network panel: {net!r}")


if __name__ == "__main__":
    which = sys.argv[1:] or ["demo", "compare"]
    if "demo" in which:
        record("demo", demo, 40)
    if "compare" in which:
        record("compare", compare, 18)
