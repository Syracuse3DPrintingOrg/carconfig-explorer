# CARCONFIG Explorer

Public, open source. One static page built by `build.py` from `data/` and
`src/template.html` into `dist/index.html`.

## Rules

- No real car data in this repo: no `.orb` files, VINs, PINs, or values copied
  from a specific car's profile. Tests use synthetic profiles.
- The page makes no network requests. Keep everything inline and keep the CSP
  (`connect-src 'none'`, script and style by hash). No inline `style=`
  attributes in markup or generated HTML; use classes.
- Credit every source. New data from someone else goes in `CREDITS.md` and
  links back to where it came from. Honor takedown requests (`TAKEDOWN.md`).
- Copy is plain and written for the page's user. No em-dashes.
- `build.py` stays standard library only. Run `uv run pytest` before a commit.
- Bump `version` in `pyproject.toml` and add a `CHANGELOG.md` entry for
  user-facing changes.

## Attribution and commit identity

- No AI attribution anywhere: no co-author trailers naming an assistant, no
  "generated with" footers, no session links, in commits, pull request, issue
  or release text, or code and workflow comments.
- Commit with the configured identity, which is GitHub's noreply address.
  Never a personal address.
- Turn the hooks on in each clone: `git config core.hooksPath .githooks`.
  They run `scripts/attribution-check.sh` on every commit message and push.
- CI runs the same check on every push and pull request
  (`.github/workflows/attribution.yml`).
