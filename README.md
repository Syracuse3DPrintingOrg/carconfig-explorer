# CARCONFIG Explorer

A searchable list of every known CARCONFIG parameter for the Polestar 2 and
other Volvo CMA and SPA cars: what each one does, its known value codes, owner
results, official sources, and warnings. Load your own OrBit `.orb` files and
it shows your car's original and current values side by side, what changed,
and which parameters apply to your car.

## Your files stay on your device

- The page reads `.orb` files in your browser. Nothing is uploaded, and
  nothing is saved after you close the tab.
- The page is not allowed to make network requests. Its Content-Security-Policy
  sets `connect-src 'none'` and allows only its own inline script, by hash. You
  can check this in your browser's developer tools (Network tab) while you load
  a file.
- It works offline. Download `carconfig-explorer.html` from the site (or build
  it yourself) and open it from disk. The same policy applies there.

An `.orb` file is a Python pickle, and a pickle can carry code. The page never
runs anything from the file: its reader understands only the few instructions
a plain list of settings uses and refuses the file on anything else.

## Using it

1. Choose one or more `.orb` files, or drag them onto the page.
2. The oldest file is the original and the newest is current. Files are
   ordered by their date on disk; use the arrows if a copy changed the dates.
3. Search by number, name, value, or note. Filter by applicability, category,
   owner result, or tag. Click a row for the full detail.
4. Download CSV saves the rows you are looking at.

**Applicable** means your newest file reads the hardware or function as fitted.
**Not applicable** is used only where it is known: the file says "Without" or
"No", or the parameter is in none of your files. Everything else is
**Unknown**.

Warnings explain what a parameter does and what a wrong value can cause. They
are not a list of things you may not change. Back up your full configuration
before any change.

## Building

Standard library Python only:

```bash
python3 build.py          # writes dist/index.html
```

Tests drive the built page in headless Chromium with synthetic profiles:

```bash
uv sync
uv run playwright install chromium
uv run pytest
```

After cloning, turn on the repository's git hooks, which check commit
messages and the commit address before they leave your machine:

```bash
git config core.hooksPath .githooks
```

## Data

| File | What it holds |
|---|---|
| `data/orbit_master_list_2023.tsv` | OrBit's parameter master list (SPAyceTech forum, February 2023) |
| `data/parameters.json` | Names, categories, descriptions, and warnings written for this project |
| `data/community.json` | Owner reports, official and press notes, general notes |

Corrections are welcome through the
[correction form](https://github.com/Syracuse3DPrintingOrg/carconfig-explorer/issues/new?template=correction.yml).
Please never post a VIN or attach `.orb` files in an issue.

## Hosting

`deploy/` has a Caddy compose stack that serves the page with matching
security headers. `deploy/deploy.sh user@host` builds, copies, starts it on
127.0.0.1:9298, and checks the hash of what landed. Put your own reverse proxy
or tunnel in front for TLS.

## Credits, licenses, takedown

The data belongs to the people credited in [CREDITS.md](CREDITS.md). The code
is MIT ([LICENSE](LICENSE)); this project's descriptions are CC BY 4.0.
To have material removed, see [TAKEDOWN.md](TAKEDOWN.md).

Not affiliated with Volvo Cars, Polestar, or SPAyceTech. Changing your car's
configuration is at your own risk.
