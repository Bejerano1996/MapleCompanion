# Umbrale Companion

[Download latest Windows version](https://github.com/Bejerano1996/MapleCompanion/releases/latest) | [All retained versions](https://github.com/Bejerano1996/MapleCompanion/releases)

A compact MapleStory Classic overlay: your current objective, quests and GPS, with extra tools one click away.

- **Next:** show your next quest objective.
- **Tabs:** quests, monsters, items, training and party quests. Hover an icon for its name.
- **Search:** click the magnifier or press Ctrl+F. Escape closes the search row.
- **Text size:** gear → 100%, 115% or 130%. Your choice is saved.
- **Visible quest details:** confirmed in-game counters can correct stale cached targets; chain and current step are shown together. Hidden counters still require visible game evidence.
- **Quest sync:** enable AUTO and show the in-game Quest Helper or an accepted Quest Summary. Visible In Progress entries are confirmed as accepted; Available entries stay suggestions. Uncertain saved quests are recoverable under Not confirmed in current view.
- **GPS:** start a route from a quest or map. Guidance docks beside the game's minimap; expand it to see the intermediate maps.

Suggestions start folded. EXP is a single line; **Details** opens the original EXP and party controls. **⊞** opens the optional session, route, reminders and saved-map tools. **¤** opens prices.

Unfinished quest items show **Buy** or **Break / collect** hints when sources are known, with a map and GPS button. **Other sources** lists alternate shops and gathering maps. Shop access requirements are displayed; breakable drops are community reports and are not guaranteed.

Monster objectives show three map suggestions with known Spawn counts and portal distances. Choose **Spawn** or **Nearest**; click a map to open GPS. **All maps** opens the full reachable list, which follows map changes. Completed objectives keep their map lists folded. Quest cards also show a short reward summary; **Rewards** opens all fixed, selectable and random item rewards.

Automatic prices use maplestory.watch. MesoWatch opens its website and supports explicitly manual price notes.

## Run

Windows 10/11, Python 3.12, and Windows OCR language support:

```bat
pip install -r requirements.txt
python app.py
```

Keep MapleStory windowed. Ctrl+Shift+S syncs from the screen; AUTO follows the game. The app does not send gameplay input.

## Build

```bat
pip install pyinstaller
python build_release.py
```

The application is written to `dist/Umbrale Companion`. The build stages new program files without deleting existing state or cache.

## Source and checks

See [INTEGRATION.md](INTEGRATION.md) for source provenance, market limitations and validation. The original Umbrale README is preserved under `docs/`.

```bat
python tests/test_compact_ui.py
python tests/test_integration.py
python tests/test_gps_docking.py
python tests/test_tool_sizes.py
python tests/test_logic.py
python tests/run_regression.py
python -m unittest discover -s tests -p "test_*model.py"
```

Logic and GPS tests use cached game indexes. OCR regression uses the supplied screenshots. The extended lifecycle check is `python tests/soak_compact_ui.py --minutes 120`; it disables game capture and global hotkeys and uses temporary fixture state.


See [RELEASES.md](RELEASES.md) for historical versions, checksums and automatic publication. Current application version: **3.47**.

**Quest references during play:** cached additional catalogs load at startup. When a visible title is absent from the main quest database, two fresh matching AUTO reads can show a separate source card with listed EXP. References expire after 15 seconds without confirmation. They do not create saved quest IDs or progress. Open **Settings → Additional quest sources**, or press **Ctrl+Shift+F while the Companion has focus**, to search locally; **Refresh** explicitly updates the public catalogs. **Near Lv** optionally limits results to your level and the preceding ten levels; it does not establish eligibility or prerequisites.

The AUTO dot reflects recent quest-title evidence: green means a nonempty reading within six seconds, gold means waiting, old, blocked or unavailable, gray means AUTO is off. Keep the game's Quest Helper visible. Covered regions are excluded from OCR; the tool cannot read invisible quests or a minimized game. Main database refreshes validate and atomically save a complete core snapshot, preserving the previous snapshot if validation or disk writing fails.

Additional quest sources: open Settings → Additional quest sources → Refresh to search the independent public catalogs from [CCPLZ](https://ccplz.cc/quests) and [MapleStory Classic](https://maplestory-classic.com/quests). Results show source, level, listed EXP and an exact-page link. These reference catalogs do not replace tracked quest IDs, requirements, routes or measured EXP. Only the two public index pages are fetched, serially at least ten seconds apart, cached for a day; refusals stop further requests. MapleStory Classic credits [MapleClassic Wiki](https://mapleclassic.wiki/) structured game data under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Original guide text and sprites are not imported or bundled. Catalog caches stay local and are excluded from releases.


NiaDB live data updates are currently paused because the operator withdrew the old tool permission. Existing cached data remains usable. See [3.38 release notes](RELEASE-3.38.md). New database content requires renewed site authorization; this release does not bypass the refusal.

## Public catalog and GPS (3.44)

Game data sources in the menu refreshes public MetaCW quest, map, NPC and monster indexes. Quest details and map pictures are fetched as needed, with a ten-second minimum request interval. No account, private API or search endpoint is used. Saved snapshots and verified map pictures work offline; caches remain local and are excluded from releases. On a new computer, open Game data sources and refresh once. NiaDB network access stays paused. Some legacy routes and item/drop details remain saved data; this is not a complete refresh of every game dataset.

GPS displays map-load errors with a click-to-retry action. Map pictures and portal coordinates are validated and kept together. Public maps without exact monster coordinates do not claim spawn dots. Quest counters from screenshots are observations, not direct server state.

3.45 recognizes incomplete Helper titles when an exact accepted chain and a unique distinctive title suffix agree. Level candidates list quests with minimum levels from your level minus ten through your level; Check fetches requirements without accepting a quest. Unknown requirements remain labeled unverified. Active quest details load in the background at the public provider rate limit.

3.46: Open the Monsters tab, search a monster and expand its card to see all reported Drops. Item names open their public information page. MetaCW data is player-reported and may be incomplete; unknown rates are labeled. Requests run in the background and verified snapshots stay local for seven days. Failures show Retry, never an invented empty drop list.

3.47 adds external Henesys.gg links for Quests, Quest Optimizer and Events in Additional quest sources. No Henesys catalog is downloaded, cached, merged or refreshed: its site notice prohibits unauthorized scraping/reproduction. MetaCW remains the primary source; Henesys links open in your browser.
