"""Fotografa pagine HTML 1920x1080 in PNG (Playwright)."""
from pathlib import Path


def render(html_files, scale=1, size=(1920, 1080)):
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
        for f in html_files:
            f = Path(f).resolve()
            pg.goto(f.as_uri())
            pg.wait_for_timeout(250)
            png = f.with_suffix(".png")
            pg.screenshot(path=str(png))
            out.append(png)
        b.close()
    return out


if __name__ == "__main__":
    import sys
    for f in render(sys.argv[1:]):
        print(f)
