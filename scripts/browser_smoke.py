"""Browser integration smoke test (requires Playwright Chromium)."""
import json
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab import Handler
from playwright.sync_api import sync_playwright

server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        page=browser.new_page(viewport={"width":1280,"height":800},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{server.server_port}")
        status=page.locator("#status")
        status.filter(has_text="Complete").wait_for(timeout=180000)
        assert page.locator(".metric").count()>0 and page.locator("#chart").is_visible()
        assert page.locator("#form").evaluate("(f)=>f.checkValidity()")
        # Alter a supported number, rerun and check the exported result.
        x=page.locator("#fields input").first
        old=float(x.input_value());step=x.get_attribute("step")
        step=float(step) if step!="any" else 1
        lo=float(x.get_attribute("min"));hi=float(x.get_attribute("max"))
        new=old+step if old+step<=hi else old-step
        x.fill(str(round(new,8)))
        assert x.evaluate("(x)=>x.checkValidity()")
        with page.expect_response(lambda r:r.url.endswith("/api/run") and r.request.method=="POST",timeout=180000) as response:
            page.locator("#run").click()
        assert response.value.ok
        status.filter(has_text="Complete").wait_for(timeout=180000)
        with page.expect_download() as dl:page.locator("#export").click()
        data=json.loads(Path(dl.value.path()).read_text())
        assert data["metrics"] and data["plot"]["series"] and abs(data["inputs"][x.get_attribute("id")]-new)<1e-8
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"horizontal overflow"
        assert not errors,errors
        print("Browser passed: default, changed parameters, computed result, JSON download, mobile layout")
        browser.close()
finally:
    server.shutdown();server.server_close();thread.join()
