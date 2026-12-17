"""Bake site-data.js into index.html so the content is in the HTML itself.

Why: search engines, LinkedIn/Slack link previews and recruiter tools often
don't run JavaScript. Without this they see an empty page.

Run after every edit to site-data.js:
    python3 tools/prerender.py
Needs Python + Playwright (pip install playwright && playwright install chromium).
The page's script still runs in the browser and re-renders the same content,
so the filters, theme toggle and copy button keep working.
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
page_path = root / "index.html"

with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto(page_path.as_uri())
    page.wait_for_selector("#proj-grid article")
    html = page.evaluate("""() => {
        const d = document.documentElement.cloneNode(true);
        d.querySelectorAll('.packet').forEach(e => e.remove());
        const hops = d.querySelector('#hops'); if (hops) hops.classList.remove('arrived');
        d.querySelectorAll('noscript').forEach(e => e.remove());
        d.removeAttribute('data-theme');
        return d.outerHTML;
    }""")
    browser.close()

page_path.write_text("<!doctype html>\n" + html + "\n", encoding="utf-8")
print("Prerendered", page_path)
