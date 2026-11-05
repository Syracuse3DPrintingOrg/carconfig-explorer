"""Build the page and drive it in a headless browser with synthetic profiles."""
from __future__ import annotations

import os
import pickle
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "dist" / "index.html"


@pytest.fixture(scope="session", autouse=True)
def built():
    subprocess.run([sys.executable, str(ROOT / "build.py")], check=True)


def write_orb(path: Path, params: dict[str, str], protocol: int = 4) -> Path:
    path.write_bytes(pickle.dumps(dict(sorted(params.items())), protocol=protocol))
    return path


class Evil:
    def __reduce__(self):
        return (os.system, ("echo hi",))


@pytest.fixture()
def files(tmp_path):
    old = write_orb(tmp_path / "old.orb", {
        "106": "11 LED, type A, Pixel Headlamp with HCM",
        "186": "01 Without heated steering wheel",
        "336": "02 With Airborne Particulate Matter Sensor",
        "452": "00 Undefined",
    })
    new = write_orb(tmp_path / "new.orb", {
        "106": "12 LED, type B, Pixel Headlamp with HCM",
        "186": "01 Without heated steering wheel",
        "336": "02 With Airborne Particulate Matter Sensor",
        "452": "01 Touch screen, no knob",
        "999": "05 Something new",
    }, protocol=2)
    os.utime(old, (1_700_000_000, 1_700_000_000))
    os.utime(new, (1_800_000_000, 1_800_000_000))
    evil = tmp_path / "evil.orb"
    evil.write_bytes(pickle.dumps({"001": Evil()}))
    return old, new, evil


def test_no_private_data_in_page():
    html = PAGE.read_text(encoding="utf-8")
    for bad in ["this car", "the car's own read", "192.168."]:
        assert bad not in html, bad
    assert not re.search(r"\b[A-HJ-NPR-Z0-9]{17}\b(?<![0-9]{17})", re.sub(r"sha256-[^']+", "", html)), "VIN-like string"


def test_page_reads_files_locally(files):
    from playwright.sync_api import sync_playwright

    old, new, evil = files
    with sync_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        browser = p.chromium.launch(**({"executable_path": exe} if exe else {}))
        page = browser.new_page()
        requests, errors = [], []
        page.on("request", lambda r: requests.append(r.url))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE.as_uri())
        assert "shown" in page.inner_text("#count")
        page.set_input_files("#pick", [str(new), str(old), str(evil)])
        page.wait_for_selector("#files li .role")
        roles = page.locator("#files li .role").all_inner_texts()
        assert roles == ["Original", "Current"]
        assert "evil.orb" in page.inner_text("#files") and "unsupported content" in page.inner_text("#files")

        page.fill("#q", "106")
        row = page.locator("tr.row", has_text="106").first
        assert "11" in row.inner_text() and "12" in row.inner_text()
        assert "Differs from original" in row.inner_text()

        page.fill("#q", "186")
        assert "Not applicable" in page.locator("tr.row").first.inner_text()
        page.fill("#q", "336")
        assert "Applicable" in page.locator("tr.row").first.inner_text()
        page.fill("#q", "999")
        assert "Added in a later file" in page.locator("tr.row").first.inner_text()

        # A parameter in the reference list but not in either file is marked not applicable.
        page.fill("#q", "001")
        assert "Not applicable" in page.locator("tr.row").first.inner_text()

        assert all(u.startswith("file:") for u in requests), requests
        assert not errors, errors
        browser.close()
