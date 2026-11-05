# Credits and data owners

CARCONFIG Explorer collects and organizes work by other people. None of it is
official Volvo Cars or Polestar information, and this project is not
affiliated with Volvo Cars, Polestar, or SPAyceTech.

## Where each part comes from

| Data | Owner | How it is used |
|---|---|---|
| OrBit, the tool that reads and writes CARCONFIG and saves `.orb` files | SPAyceTech | Named so people know which files the page reads. Get OrBit from [forums.spaycetech.com](https://forums.spaycetech.com/). |
| Parameter names and value codes marked "Orbit list" (`data/orbit_master_list_2023.tsv`) | SPAyceTech and the OrBit community | Taken from the forum thread [Master List of Config Items & Settings](https://forums.spaycetech.com/showthread.php?tid=9) (February 2023). Every parameter that uses it links back to that thread. |
| Owner reports (`data/community.json`, `reports` and `values`) | The SPAyceTech forum members who posted them | Short summaries in our own words, each linking to the original thread. No posts are copied. |
| Official and press notes (`data/community.json`, `official`) | Euro NCAP, Polestar (owner's manuals and press pages), NHTSA, the US Code of Federal Regulations (FMVSS 141), Jalopnik, Autoevolution | One or two sentence summaries with a link to each source. |
| Parameter descriptions, categories, and warnings (`data/parameters.json`) | This project | Written from the sources above and from reading real profiles. |

## Licenses

- The code (`build.py`, `src/`, `tests/`, `deploy/`) is under the MIT license in `LICENSE`.
- The descriptions and warnings this project wrote (`data/parameters.json`) are
  under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Everything credited to someone else above stays theirs. It is not
  relicensed by this project. If you reuse it, credit the owner and link the
  source, as this project does.
- Volvo, Polestar, and OrBit are trademarks of their owners, used only to say
  what the data refers to.

To have anything removed or credited differently, see [TAKEDOWN.md](TAKEDOWN.md).
