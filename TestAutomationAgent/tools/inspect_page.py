#!/usr/bin/env python3
"""
Tool: Inspect a live web page using Playwright.

Outputs JSON with: title, headings, forms, buttons, inputs, nav links, all hrefs.
Saves a screenshot to screenshots/ directory.

Usage:
    python tools/inspect_page.py --url https://example.com
    python tools/inspect_page.py --url https://example.com --screenshot homepage.png
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional


def inspect(url: str, screenshot_name: Optional[str] = None) -> dict:
    from playwright.sync_api import sync_playwright

    screenshots_dir = Path("screenshots")
    screenshots_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                ignore_https_errors=True,
            )
            page = context.new_page()

            try:
                page.goto(url, wait_until="networkidle", timeout=20000)
            except Exception:
                page.goto(url, wait_until="load", timeout=20000)

            title = page.title()

            headings = []
            for level in range(1, 4):
                for el in page.query_selector_all(f"h{level}"):
                    try:
                        text = el.inner_text().strip()
                        if text:
                            headings.append({"level": level, "text": text[:120]})
                    except Exception:
                        pass

            forms = []
            for form in page.query_selector_all("form"):
                inputs = []
                for inp in form.query_selector_all("input, select, textarea"):
                    try:
                        inp_type = inp.get_attribute("type") or "text"
                        if inp_type == "hidden":
                            continue
                        inputs.append({
                            "type": inp_type,
                            "name": inp.get_attribute("name") or inp.get_attribute("id") or "",
                            "placeholder": inp.get_attribute("placeholder") or "",
                            "aria_label": inp.get_attribute("aria-label") or "",
                            "required": inp.get_attribute("required") is not None,
                        })
                    except Exception:
                        pass
                submit_btns = []
                for btn in form.query_selector_all("button[type=submit], input[type=submit]"):
                    try:
                        submit_btns.append(
                            btn.inner_text().strip() or btn.get_attribute("value") or "Submit"
                        )
                    except Exception:
                        pass
                action = ""
                try:
                    action = form.get_attribute("action") or ""
                except Exception:
                    pass
                forms.append({"action": action, "inputs": inputs, "submit_buttons": submit_btns})

            buttons = []
            for btn in page.query_selector_all("button, [role=button], a.btn, input[type=button]"):
                try:
                    text = btn.inner_text().strip()
                    aria = btn.get_attribute("aria-label") or ""
                    label = text or aria
                    if label and len(label) < 100:
                        buttons.append({"text": label, "type": btn.get_attribute("type") or ""})
                except Exception:
                    pass

            inputs_standalone = []
            for inp in page.query_selector_all("input:not(form input), textarea:not(form textarea)"):
                try:
                    inp_type = inp.get_attribute("type") or "text"
                    if inp_type == "hidden":
                        continue
                    inputs_standalone.append({
                        "type": inp_type,
                        "name": inp.get_attribute("name") or inp.get_attribute("id") or "",
                        "placeholder": inp.get_attribute("placeholder") or "",
                    })
                except Exception:
                    pass

            nav_links = []
            for a in page.query_selector_all("nav a, header a, [role=navigation] a"):
                try:
                    href = a.get_attribute("href") or ""
                    text = a.inner_text().strip()
                    if href and text:
                        nav_links.append({"text": text[:80], "href": href})
                except Exception:
                    pass

            all_hrefs = []
            seen_hrefs = set()  # type: ignore
            for a in page.query_selector_all("a[href]"):
                try:
                    href = a.get_attribute("href") or ""
                    if href and href not in seen_hrefs and not href.startswith(("#", "mailto:", "javascript:")):
                        seen_hrefs.add(href)
                        all_hrefs.append(href)
                except Exception:
                    pass

            if screenshot_name:
                shot_path = screenshots_dir / screenshot_name
            else:
                safe = url.replace("://", "_").replace("/", "_").replace(".", "_")[:50]
                shot_path = screenshots_dir / f"{safe}.png"

            page.screenshot(path=str(shot_path), full_page=False)
            context.close()
        finally:
            browser.close()

    return {
        "url": url,
        "title": title,
        "headings": headings[:15],
        "forms": forms[:10],
        "standalone_inputs": inputs_standalone[:10],
        "buttons": buttons[:30],
        "nav_links": nav_links[:20],
        "all_hrefs": all_hrefs[:50],
        "screenshot": str(shot_path),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect a web page with Playwright")
    parser.add_argument("--url", required=True, help="URL to inspect")
    parser.add_argument("--screenshot", default=None, help="Screenshot filename")
    args = parser.parse_args()

    try:
        result = inspect(args.url, args.screenshot)
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(json.dumps({"error": str(e), "url": args.url}), file=sys.stderr)
        sys.exit(1)
