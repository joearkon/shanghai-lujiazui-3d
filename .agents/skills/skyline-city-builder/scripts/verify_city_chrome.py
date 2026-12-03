#!/usr/bin/env python3
"""
Universal Headless Chrome Visual & Functional QA Script for Skyline 3D Cities.
Usage:
  python .agents/skills/skyline-city-builder/scripts/verify_city_chrome.py --slug otaru --port 8765 --out ./qa_out
"""
import argparse
import os
import sys
from playwright.sync_api import sync_playwright


def check_overlap(box_a, box_b):
    if not box_a or not box_b:
        return False
    return not (
        box_a["right"] <= box_b["left"]
        or box_b["right"] <= box_a["left"]
        or box_a["bottom"] <= box_b["top"]
        or box_b["bottom"] <= box_a["top"]
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="otaru", help="Route slug (e.g. otaru, tokyo, or empty for /)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--out", default="./qa_screenshots")
    ap.add_argument("--wait-ms", type=int, default=4500)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    slug = args.slug.strip("/")
    base_url = f"http://localhost:{args.port}/{slug}" if slug else f"http://localhost:{args.port}/"
    tag = slug or "shanghai"

    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )
        pg = browser.new_page(viewport={"width": 1440, "height": 900})
        pg.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
        pg.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)

        # 1. Intro Screen (ZH) + World Destinations Panel check
        pg.goto(f"{base_url}?lang=zh", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(args.wait_ms)
        pg.screenshot(path=os.path.join(args.out, f"qa_{tag}_intro_zh.png"))

        intro_boxes = pg.evaluate("""() => {
          const t = document.querySelector('.intro-title')?.getBoundingClientRect();
          const w = document.querySelector('#sp-world-panel')?.getBoundingClientRect();
          return { title: t, worldPanel: w };
        }""")
        print("INTRO_BOXES:", intro_boxes)
        if check_overlap(intro_boxes.get("title"), intro_boxes.get("worldPanel")):
            errors.append("LAYOUT_OVERLAP: Intro title overlaps World Destinations panel!")

        # 2. Enter 3D Scene (simulate inbound flight arrival to skip intro cleanly)
        pg.goto(f"{base_url}?from=shanghai&lang=zh", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(args.wait_ms)
        pg.screenshot(path=os.path.join(args.out, f"qa_{tag}_scene_zh.png"))

        # Check Top-Bar overlap
        top_boxes = pg.evaluate("""() => {
          const brand = document.querySelector('.brand-card')?.getBoundingClientRect();
          const dock  = document.querySelector('.sp-dock')?.getBoundingClientRect();
          const right = (document.querySelector('.top-actions') || document.querySelector('.mode-switch'))?.getBoundingClientRect();
          return { brand, dock, right };
        }""")
        print("TOPBAR_BOXES:", top_boxes)
        if check_overlap(top_boxes.get("brand"), top_boxes.get("dock")) or check_overlap(top_boxes.get("dock"), top_boxes.get("right")):
            errors.append("LAYOUT_OVERLAP: Top HUD bar items overlap!")

        # Check Music Player & Copyright Popover
        pg.click("#sp-m-copy-btn")
        pg.wait_for_timeout(250)
        copy_txt = pg.evaluate("() => document.getElementById('sp-m-copy')?.innerText || ''")
        print("MUSIC_COPYRIGHT_OK:", len(copy_txt) > 20)
        if len(copy_txt) <= 20:
            errors.append("MUSIC_UI: Copyright popover did not open or has empty text!")
        pg.click("#sp-mc-close")

        # 3. Switch to English & verify full EN UI
        pg.click('.hud-top [data-splang="en"]')
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(args.out, f"qa_{tag}_scene_en.png"))

        # 4. Aggressive Wheel Zoom-Out & Zoom-In anti-clipping check
        pg.mouse.move(720, 450)
        for _ in range(8):
            pg.mouse.wheel(0, 2400)
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(args.out, f"qa_{tag}_max_zoomout.png"))

        for _ in range(10):
            pg.mouse.wheel(0, -2400)
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(args.out, f"qa_{tag}_max_zoomin.png"))

        browser.close()

    print("ERRORS:", len(errors), errors)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
