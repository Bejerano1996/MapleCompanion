# Umbrale Companion 3.42

Quest sync now reads the visible in-game journal tab. In Progress entries become accepted quest candidates; Available entries become suggestions, including during manual Sync. Journal offers are excluded from helper tracking. Selected-tab color verifies the mode even when OCR misses the white In Progress text.

The stale Embers in the Garden example now moves to Not confirmed in current view after two coherent journal observations, while Arwen and the Glass Shoe is recognized. Unconfirmed cards keep progress and can be restored. A scrolled-off entry does not prove completion; no hidden journal or game memory is read.

Suggestions open on the first feature upgrade. Offers actually read from Available are prioritized and labeled Seen in Available. Other suggestions use the cached level/prerequisite model and are estimates. Show each desired journal page in game to read it; Companion never scrolls or clicks the game.

Validation: supplied static screenshot and capture pipeline, 16 journal boundary tests, native journal/Available integration, 66 recorded OCR checks, and isolated existing quest, UI, GPS, EXP and party suites. No live-game verification. Existing provider access restrictions remain enabled.

Quit Companion and MesoWatch normally before replacing software. Preserve state.json and cache.
