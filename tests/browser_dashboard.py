"""Prueba opcional de navegador con datos interceptados SINTÉTICOS, nunca AWS.

Ejecutar desde raíz: python -m tests.browser_dashboard no es necesario;
usar python tests/browser_dashboard.py (agrega raíz de manera explícita).
"""

import json
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.storage_function import validate_record  # noqa: E402
from reports.exporter import snapshot  # noqa: E402
from scripts.serve_reports import create_server  # noqa: E402


def dataset(now):
    rows = []
    for number in range(1, 22):
        observed = now - 120000 + number * 1000
        other = number == 21
        reported = {
            "schemaVersion": 4,
            "messageId": "p4-" + "a" * 24 + f"-{number}",
            "observedAtMs": observed,
            "sampledAt": observed // 1000,
            "publishedAtMs": observed + 100,
            "presence": True,
            "pirReady": True,
            "levelReady": True,
            "lowLevel": not other,
            "ledColor": "green" if other else "red",
            "automatic": True,
            "cooldownSeconds": 300,
            "cyclesSinceBoot": number,
            "uptimeSeconds": 600 + number,
            "droppedRecords": 0,
            "servoState": "idle",
            "servoAngle": 0,
            "recordKind": "event",
            "event": {
                "actuator": "servo",
                "from": "returning",
                "to": "idle",
                "origin": "edge" if number % 2 else "voz",
            },
        }
        if number % 2 == 0:
            reported.pop("servoState")
            reported.pop("servoAngle")
            reported.update(
                schemaVersion=5, motorState="recovering", motorEnabled=False,
                motorPulseMs=500, motorRecoveryMs=3000,
            )
            reported["event"].update(
                actuator="motor", **{"from": "powered", "to": "recovering"}
            )
        rows.append(
            validate_record(
                {
                    "thingName": "ambientador-dos" if other else "thing",
                    "receivedAtMs": observed + 200,
                    "reported": reported,
                },
                observed + 300,
            )
        )
    return snapshot(
        rows,
        ["thing", "ambientador-dos"],
        now - 600000,
        now,
        now,
        "synthetic",
        {"complete": True, "pages": 0, "readUnits": 0},
    )


def main():
    server = create_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    screenshots = ROOT / ".local/dashboard-tests"
    screenshots.mkdir(parents=True, exist_ok=True)
    state = {"data": dataset(int(time.time() * 1000)), "failed": False}
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1360, "height": 1000})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.route(
                "**/data/snapshot.json",
                lambda route: route.fulfill(
                    content_type="application/json", body=json.dumps(state["data"])
                ),
            )
            page.route(
                "**/data/status.json",
                lambda route: route.fulfill(
                    content_type="application/json", body=json.dumps({"ok": not state["failed"]})
                ),
            )
            page.goto(f"http://127.0.0.1:{server.server_port}")
            try:
                expect(page.locator("#cycles")).to_have_text("20")
            except AssertionError:
                print("Diagnóstico de fixture:", page.locator("#notice").inner_text(), errors)
                page.screenshot(path=str(screenshots / "failure-synthetic.png"), full_page=True)
                raise
            expect(page.locator("#source")).to_contain_text("SINTÉTICA")
            expect(page.locator("#level")).to_have_text("Nivel bajo")
            expect(page.locator("#page")).to_have_text("Página 1 de 2")
            page.locator("#next").click()
            expect(page.locator("#page")).to_have_text("Página 2 de 2")
            page.screenshot(path=str(screenshots / "desktop-synthetic.png"), full_page=True)
            page.locator("#thing").select_option("ambientador-dos")
            page.locator("#apply").click()
            expect(page.locator("#cycles")).to_have_text("1")
            expect(page.locator("#level")).to_have_text("Suficiente")
            with page.expect_download() as download:
                page.locator("#download").click()
            downloaded = json.loads(Path(download.value.path()).read_text(encoding="utf-8"))
            assert len(downloaded["records"]) == 1
            assert downloaded["records"][0]["thingName"] == "ambientador-dos"
            assert downloaded["browserFirstSeen"][0]["firstSeenAtMs"] > 0
            # Ventana vacía dentro de la exportación: mostrar desconocido, no cero.
            start_value = page.locator("#start").input_value()
            page.locator("#end").fill(start_value)
            page.locator("#apply").click()
            expect(page.locator("#cycles")).to_have_text("—")
            page.locator("#latest").click()
            state["failed"] = True
            expect(page.locator("#notice")).to_contain_text("falló", timeout=12000)
            expect(page.locator("#cycles")).to_have_text("1")
            state["failed"] = False
            state["data"]["generatedAtMs"] = int(time.time() * 1000)
            new = dict(state["data"]["records"][-1])
            new["thingName"] = "ambientador-dos"
            new["messageId"] = "p4-" + "b" * 24 + "-1"
            state["data"]["records"].append(new)
            expect(page.locator("#cycles")).to_have_text("2", timeout=12000)
            page.set_viewport_size({"width": 390, "height": 844})
            page.screenshot(path=str(screenshots / "mobile-synthetic.png"), full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            browser.close()
        print(
            "Navegador: filtros, descarga, paginación, ventana vacía, error, actualización y móvil OK."
        )
        print("Capturas SINTÉTICAS en .local/dashboard-tests; no son evidencia física.")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


if __name__ == "__main__":
    main()
