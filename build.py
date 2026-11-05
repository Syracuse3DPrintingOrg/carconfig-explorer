"""Build the CARCONFIG Explorer page.

Reads the reference data in data/ and writes one self-contained HTML file to
dist/index.html. The page has no external requests: the data, styles, and
script are all inline, and a Content-Security-Policy with hashes of the inline
script and style blocks every network request.

Run: python3 build.py   (standard library only)
"""
from __future__ import annotations

import base64
import csv
import datetime
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
REPO = "https://github.com/Syracuse3DPrintingOrg/carconfig-explorer"
FORUM = "https://forums.spaycetech.com/showthread.php?tid={}"
MASTER_THREAD = FORUM.format(9)
EMAIL = "info@syracuse3Dprinting.com"

CAT_WORDS = [
    ("Airbags and restraints", "AIRBAG BELT PRE-TENSION PYRO"),
    ("Driver assistance", "PARKING ASSIST TRAFFIC LANE ALERT CAMERA DRIVER ALERT WARNING PEB"),
    ("Lighting", "LIGHT LAMP ILLUMIN"),
    ("Seats and interior", "SEAT ROW REST LUMBAR CUP"),
    ("Infotainment and displays", "AUDIO SPEAKER AMPLIFIER MIRACAST NAVIGATION INFOTAINMENT DISPLAY VIDEO CELLULAR STEERING WHEEL BUTTONS RECORDER"),
    ("Locks, keys, alarm", "KEY DOOR"),
    ("Climate", "REFRIGERANT COOLANT"),
    ("Chassis, brakes, steering", "BRAKE WIPER"),
    ("Vehicle and market", "YEAR CDS SWITCH"),
]
NONE = "No Polestar 2 report"


def guess_category(name: str) -> str:
    for cat, words in CAT_WORDS:
        if any(w in name.upper() for w in words.split()):
            return cat
    return "Other"


def load_master() -> dict[int, dict]:
    master: dict[int, dict] = {}
    with open(DATA / "orbit_master_list_2023.tsv", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            m = master.setdefault(int(r["param"]), {"name": r["name"], "values": {}})
            m["values"].setdefault(r["code"].upper(), " ".join(r["meaning"].split()))
    return master


def rows() -> list[dict]:
    params = json.loads((DATA / "parameters.json").read_text(encoding="utf-8"))
    comm = json.loads((DATA / "community.json").read_text(encoding="utf-8"))
    master = load_master()
    p = {int(k): v for k, v in params["params"].items()}
    reports = {int(k): v for k, v in comm["reports"].items()}
    official = {int(k): v for k, v in comm["official"].items()}
    cvals = {int(k): v for k, v in comm.get("values", {}).items()}
    srs, tires = set(params["srs"]), set(params["tire_targets"])

    out = []
    for n in sorted(set(p) | set(master) | set(reports) | set(official) | set(cvals)):
        ref, m = p.get(n, {}), master.get(n, {})
        mname = m.get("name", "")
        values: dict[str, str] = {}
        for code, label in cvals.get(n, {}).get("values", {}).items():
            values[code] = f"{label} (owner report)"
        for code, label in m.get("values", {}).items():
            values.setdefault(code, f"{label} (Orbit list)")
        links = []
        if m:
            links.append(MASTER_THREAD)
        rep = reports.get(n)
        threads = (rep or {}).get("threads", []) + cvals.get(n, {}).get("threads", [])
        links += [FORUM.format(t) for t in threads]
        links += cvals.get(n, {}).get("links", [])
        if n in official:
            links += official[n]["links"]
        warning = ref.get("warning", "")
        if n in srs:
            warning = (warning + " " + params["srs_warning"]).strip()
        if n in tires:
            warning = params["tire_warning"]
        tags = ["Warning"] if warning else []
        if not m:
            tags.append("Not in the 2023 Orbit list")
        module = ref.get("module", "")
        out.append({
            "index": n,
            "name": ref.get("name") or (mname.capitalize() if mname else "Unlabeled (only the value is known)"),
            "category": ref.get("category") or guess_category(mname),
            "what": ref.get("what", ""),
            "orbit_name": mname,
            "module": f"{module} (inferred from fault codes logged on one Polestar 2)" if module else "",
            "values": values,
            "warning": warning,
            "owner_result": (rep or {}).get("result", NONE),
            "owner_report": (rep or {}).get("text", ""),
            "official": official.get(n, {}).get("text", ""),
            "links": list(dict.fromkeys(links)),
            "tags": tags,
        })
    return out, comm["general"]


def meta(general: list[str], count: int) -> dict:
    gen = "".join(f"<li>{g}</li>" for g in general)
    return {
        "legend": (
            "<p><b>Original and current.</b> When you load more than one file, the oldest is the original and the newest is current. "
            "Files are ordered by their date on your disk; use the arrows to fix the order if a copy changed the dates. "
            "A value that differs between the two is highlighted.</p>"
            "<p><b>Applicable</b> means your newest file reads the hardware or function as fitted (its label starts with \"With\"). "
            "<b>Not applicable</b> is used only where it is known: the label says \"Without\" or \"No\", or the parameter is in none of your files, "
            "which means your car's software does not expose it. Everything else is <b>Unknown</b>. Without a file loaded, nothing is marked.</p>"
            "<p><b>Values</b> come from your own files first, then Orbit's February 2023 master list, then owner posts. "
            "The 2023 list is cut short in a few places and lacks some newer items. Labels change with Orbit's database version, "
            "so compare the two-character codes, not the wording.</p>"
            "<p><b>Owner reports</b> are results posted on the SPAyceTech forum. Only a result on a Polestar 2 counts as Works or Not working; "
            "reports from other models are shown as context.</p>"
            "<p><b>Warnings</b> explain what a parameter does and what a wrong value can cause. They are not a list of things you may not change. "
            "Back up your full configuration before any change and keep that backup.</p>"
            f"<ul>{gen}</ul>"
        ),
        "credits": (
            "<p>This page collects and organizes work by others. Each item links to its source. None of it is official Volvo or Polestar information.</p><ul>"
            "<li><b>OrBit and the parameter master list</b>: SPAyceTech and the OrBit community. Parameter names and value codes marked "
            f"\"Orbit list\" come from the <a href=\"{MASTER_THREAD}\" target=\"_blank\" rel=\"noopener noreferrer\">Master List of Config Items &amp; Settings</a> "
            "thread on the SPAyceTech forum (February 2023). OrBit is SPAyceTech's tool; this project is not affiliated with SPAyceTech. "
            "Visit <a href=\"https://forums.spaycetech.com/\" target=\"_blank\" rel=\"noopener noreferrer\">forums.spaycetech.com</a> to get OrBit and support its authors.</li>"
            "<li><b>Owner reports</b>: the members of the SPAyceTech forum who posted their results. Each report is a short summary in our words "
            "with a link to the original thread.</li>"
            "<li><b>Official and press sources</b>: Euro NCAP, Polestar owner's manuals and press pages, NHTSA (recall 25V-409 and a technical service bulletin), "
            "the US Code of Federal Regulations (FMVSS 141), Jalopnik, and Autoevolution, each linked where used.</li>"
            "<li><b>Descriptions and warnings</b>: written for this project from the sources above and from reading real profiles. "
            "Released under CC BY 4.0.</li>"
            "<li><b>Volvo, Polestar, and OrBit</b> are trademarks of their owners. They are used here only to say what the data refers to.</li>"
            f"</ul><p>The page code is open source under the MIT license: <a href=\"{REPO}\" target=\"_blank\" rel=\"noopener noreferrer\">{REPO.replace('https://', '')}</a>.</p>"
        ),
        "takedown": (
            "<p>If you own any of the material here (a forum post, the master list, an image, a trademark) and want it removed or credited differently, "
            "we will remove it. You do not need to give a reason.</p><ul>"
            f"<li><b>Open a takedown request</b> on GitHub: <a href=\"{REPO}/issues/new?template=takedown.yml\" target=\"_blank\" rel=\"noopener noreferrer\">takedown request form</a>. "
            "It asks only what to remove and how to reach you.</li>"
            f"<li><b>Prefer not to post publicly?</b> Email <a href=\"mailto:{EMAIL}?subject=CARCONFIG%20Explorer%20takedown\">{EMAIL}</a> with what to remove. "
            f"<a href=\"{REPO}/blob/main/TAKEDOWN.md\" target=\"_blank\" rel=\"noopener noreferrer\">TAKEDOWN.md</a> has the full process.</li>"
            f"<li><b>Spotted a wrong value or description?</b> <a href=\"{REPO}/issues/new?template=correction.yml\" target=\"_blank\" rel=\"noopener noreferrer\">Send a correction</a>.</li>"
            "</ul><p>Material named in a valid request is taken off this page and out of the repository, usually within a few days.</p>"
        ),
        "footer": (
            f"{count} parameters. Built {datetime.date.today().isoformat()}. "
            f"<a href=\"{REPO}\" target=\"_blank\" rel=\"noopener noreferrer\">Source code</a> (MIT). "
            "Not affiliated with Volvo Cars, Polestar, or SPAyceTech. Changing your car's configuration is at your own risk."
        ),
    }


def sha(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def main() -> None:
    data, general = rows()
    html = (HERE / "src" / "template.html").read_text(encoding="utf-8")
    m = meta(general, len(data))
    # Escape "</" so data can never close the script tag early.
    blob = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*META*/{}", blob(m)).replace("/*DATA*/[]", blob(data))
    script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    csp = ("default-src 'none'; " f"script-src {sha(script)}; style-src {sha(style)}; "
           "img-src 'self' data:; connect-src 'none'; form-action 'none'; base-uri 'none'")
    html = html.replace("/*CSP*/", csp)
    (HERE / "dist").mkdir(exist_ok=True)
    (HERE / "dist" / "index.html").write_text(html, encoding="utf-8")
    (HERE / "dist" / "csp.txt").write_text(csp + "\n", encoding="utf-8")
    print(f"{len(data)} parameters, {len(html) // 1024} KB")


if __name__ == "__main__":
    main()
