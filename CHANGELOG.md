## 3.43

- Retry bounded masked Quest Summary crops when whole-game OCR omits footer buttons or objective counters.
- Bind a renamed in-game chain header to an exact current step only when the selected blue list row/header agree and matching objective counters corroborate the step. Show chain and step together without changing the canonical catalog title.
- Read accepted selected-detail progress even outside Quest Helper. Confirm observed requirement targets separately from the stale catalog, apply a copy in the current runtime, and preserve validated per-character target observations across reloads. The cached catalog remains untouched.
- Prioritize the freshly confirmed selected detail in the title-row objective unless the user pinned another quest.
- Apply the same detail logic to Sync quests / Reset, with fresh captured evidence only. Do not import Available, Completed or prose-only titles as accepted journal entries.
- A differently named observed chain cannot prove old cached prerequisites completed. Preserve normal prerequisite logic for corroborated existing chains.
- Reproduced the supplied Echoes of the Past / Natural Adhesive image: cached 50 versus visible 0/40 Raffles, plus 58/25 Raffle Petals. Verified static-image full/cropped sequences, AUTO and Reset native widgets, recorded OCR and EXP regressions. No live-game verification claimed.

## 3.42

- Read the selected Available / In Progress / Completed journal tab using OCR plus selected-tab color. Recover omitted white tab text only with an independently read QUEST header and a clear red tab. Reject covered, ambiguous and incomplete journal frames.
- Import uniquely identified visible In Progress entries after confirmation, including selected truncated quest headers. Retain the complete journal crop for responsive follow-up reads; exclude journal offers from helper tracking.
- Park saved active cards not confirmed in the current journal/helper view after two fresh coherent reads. Preserve progress and offer Restore; a scrolled-off quest is never marked completed from absence alone.
- Read Available quests as suggestions only, including manual sync. Prioritize observed offers, label them Seen in Available, and show them even when cached prerequisites or routes are missing. Show suggestions on the first feature upgrade, then preserve the user's folding preference.
- Reproduced the stale Embers in the Garden card on 3.41 and validated the fix with the supplied static journal image, isolated native widgets, OCR fixtures and EXP regressions. No live-game verification claimed.

## 3.41

- Recognize accepted quest details with Quest Summary and Forfeit, including unique near-exact OCR titles and quests without counters. Helper headers allow zero-counter stages and an empty helper to be observed.
- Retire confirmed chain prerequisites after two fresh observations of an accepted successor. Verify missing helper quests on full scans; park uncertain disappearances outside the active list, preserving progress and offering Restore.
- Add Forgotten Hollow entrance GPS buttons for Welcome to the Hollow, with abyss instructions from the in-game summary and retained guide. Do not fabricate a direct portal to the destination.
- Show travel stages as travel instead of premature turn-in. Known maps read from accepted summaries have GPS links.
- Validated on the supplied static quest image, recorded OCR fixtures, lifecycle boundary simulations and isolated native-widget checks. No live-game verification is claimed. Provider access restrictions remain unchanged.

## 3.40

- Load saved CCPLZ / MapleStory Classic catalogs on startup. Match exact visible quest titles locally, confirm automatic reads twice, expire old references, and show attributed EXP without inventing game IDs or objectives.
- Add a reusable quest-source window, local Ctrl+Shift+F shortcut, multiword search and optional nearby-level filter. Saved main data stays visible after failed refresh; reference mode remains available without a primary cache.
- Publish provider catalog mappings without mutating searches already in progress, preventing a refresh/search race.
- Publish validated core cache snapshots atomically with SHA-256 verification and previous-generation recovery. Reject malformed records before changing memory or disk; isolate forced refreshes from other threads.
- Keep saved shop records and pages through malformed optional responses and invalid prices, including on restart.
- Preserve the previous guide-page group after an interrupted or malformed optional update, including on restart.
- Reject stale quest/context callbacks after delays, journal edits, reset or AUTO changes. Require a full scan before retiring a quest missing from a focused crop.
- Identify the game using window metadata, mask higher windows and skip covered regions. A browser title or unavailable game no longer triggers desktop OCR. AUTO shows actual reading freshness.
- Cache repeated title matching and preserve pending state when the native window closes. Improve source-dialog positioning and reuse its widgets.

## 3.39

- Connect searchable CCPLZ and MapleStory Classic public quest catalogs, with exact source links, level and listed EXP.
- Cache catalogs locally for one day and load only on explicit request, in the background with serial ten-second spacing.
- Preserve prior records on failed refresh; stop a provider after HTTP 403/429. Never infer missing EXP as zero or overwrite tracked quest IDs, requirements, GPS or measured EXP.

## 3.38

- Stop all automatic NiaDB requests while this tool's withdrawn permission awaits renewal; cached data remains usable.
- Enforce one shared, serial request every ten seconds after renewed authorization, and stop on HTTP 403/429 without retries.
- Commit refreshed game indexes only after complete validation, preserving existing indexes on format/network failure.
- Add NiaDB data status, cache dates and background refresh controls; distinguish paused provider access from generic loading errors.
- Preserve the 3.37 error-details improvements and use a public project contact in the proposed User-Agent.

## 3.37

- Use a product-only HTTP User-Agent without an embedded personal identifier. Verified successful downloads of quest pages and minimap images that failed with the old request identity.
- Distinguish HTTP 403, missing pages/images, rate limits, timeouts, DNS and TLS errors instead of labeling every background failure as missing game data.
- Click a background error to open its full selectable details; retain the original hover text.
- Add request-identity and error-presentation regression tests to the Windows release workflow.

## 3.0.0

- Reconcile session EXP against validated character-bar differences, including party rewards, quest gains, level-ups and net death losses. Visible notices remain a marked fallback and are never added twice to authoritative EXP.
- Calibrate the character from matching numeric EXP and percentage instead of guessing a level from a percentage-only drop.
- Add a compact, selected-monster kills-to-next-level forecast with eligible-party settings and a personal EXP/kill override.
- Keep party notices as an observed breakdown and mesos as observed pickups; preserve unclear-message handling and duplicate protection.
- Add isolated three-hour regression and long-lived simulated-session validation, with resource and accounting checks.

## 2.7.1

- Poll active reward logs roughly twice per second, limited to one OCR job at a time.
- Preserve pending notification rows while amounts are unclear; credit later recognized amounts once, without recounting old pickups or base EXP.
- Tolerate brief OCR dropouts and disclose unclear amounts.

- Accept full-width OCR punctuation and joined words in party EXP notices.
- Refine small reward-log images before OCR. Unknown or obscured amounts remain uncounted.
- Display party EXP separately inside the total; bonus messages never add kills.

## 2.7.0

- Session totals now read visible EXP and mesos notifications automatically while running, using local CPU OCR.
- Existing notifications are a baseline; pause/resume, stale callbacks and repeated frames do not duplicate gains. Missing continuity is rebaselined.
- Kills are explicitly approximate EXP-event counts including shared party EXP, not an exact personal kill counter.
- Auto totals refresh live and cannot be overwritten by stale manual fields. Costs remain manual; manual mode remains available.
- Screen reading can miss faded or hidden messages; keep the lower-right reward log visible.

## 2.6.1

- Monster cards use an inset thumbnail and two text lines so names and stats fit narrow windows.
- Shorter search hint; thumbnail padding prevents rounded corners from masking sprites.
- Layout checked at widths 340, 360 and 480 with all three font scales.

## 2.6.0

- Monster and quest NPC thumbnails load asynchronously with a disk cache.
- MesoWatch opens in a WebView2 window with the requested search already filled; exact matches open automatically.
- Job Test monster variants are excluded; regular Evil Eye keeps its eight known maps.
- PQ guides remain accessible while game indexes are unavailable.
- Consistent tools icon and coin price icon.

# Changelog

## 2.4.0-companion — per-monster maps and quest rewards

- Inline monster locations below objectives: known spawn counts and portal distance from the current map, sorted by Spawn or Nearest. Click a map to open native GPS with that monster highlighted.
- Three maps by default; all-map lists update when the current map changes. Completed objectives keep their maps folded.
- All cached spawn locations are considered, rather than only the previous eight-map guide shortlist.
- Every tracked quest has a concise reward summary and a full Rewards dialog. Fixed items, selectable items and random pools are separated, with reported chances where available.

## 2.3.0-companion — quest item sources

- Unfinished quest items show a compact shop or breakable source with a GPS action.
- Show merchant price and citizenship requirements; prefer unrestricted nearby sources.
- Read breakable links and spawn maps from the item's public database page, including plants and boxes. Mark community drop reports as such and avoid claiming guaranteed drops.
- Other sources opens the remaining shops and maps; completed objectives hide acquisition hints.
- Include shop and gathering maps in the quest itinerary. Upgrade cached quest guides to schema 4.
- Includes the 2.2.1 first-run HTTPS packaging fix; no saved-state level changes are performed by deployment.

## 2.2.1-companion — first-run HTTPS fix

- Include the SSL runtime's required certificate-policy resource in Windows builds. Fresh installations can load game data without relying on a pre-existing cache.
- Preserve certificate and hostname verification.
- Add `--check-data report.json` for validating HTTPS initialization, game indexes and window detection in the packaged application.
- Verified loading 401 quests, 453 maps and 206 monsters from a fresh packaged installation; the desktop copy resumed reading live maps and quests after the missing resource was restored.

## 2.2.0-companion — compact presentation

- 360-pixel default panel, a single profile row, and search on demand.
- Folded suggestions; EXP details and party settings open separately.
- Saved 100%, 115% and 130% text sizes apply to Companion controls, native lists, dialogs, tooltips and GPS; header controls keep their footprint.
- Short messages with detailed status on hover; a compact Retry state when game indexes cannot load.
- Manual quest addition is on the main screen; clearing the list is under settings and retains confirmation.
- The native Umbrale quest engine, Trainer, PQ guides, minimap docking and route steps are retained.

## 2.1.0-companion — source integration

- Full Umbrale source combined with the Companion light interface, tools and public market client.
- MesoWatch website lookup and explicitly manual price notes.
- Full source and a standalone Windows executable, built without depending on an older compiled Companion engine.

## 2.0.0 — UMBRΛLE

The first release under the new name: a redesigned in-game overlay.

- New identity: the UMBRΛLE sigil and icon, an obsidian / arcane-violet palette, thin rims.
- Collapsible overlay: a compact title row (next objective + progress bar) that expands into a
  floating panel; settings menu, pin, opacity, text size, auto-collapse when you go back to the game.
- Counts without the in-game Quest Helper, from the game's own gold progress lines.
- Focus on one quest: all its objectives under the collapsed title row.
- GPS strip docked to the game's minimap, matching its height and following it on every map change.
- Location read from inside the minimap window, at any resolution or UI scale; misreads can be
  corrected and are remembered.
- Slim quest cards with progress bars; the panel reopens after "Reset from Quest window".
- Opening UMBRΛLE again brings the running one forward instead of starting a second copy.

## 3.0.1 — UI responsiveness
- Monster typing bursts coalesce into one render after 150 ms; switching tabs cancels the visual update.
- Background callback batches yield after 8 ms or 12 results; pending results continue after 10 ms, preserving order.
- A single expensive callback can still exceed the budget; OCR recognition settings are unchanged.
- Verified synthetic burst scheduling and native monster/PQ/training UI regression.

## 3.0.2 — Training capture follow-up
- Narrower floating-reward capture region to improve small text recognition.
- Read validated EXP HUD each second when the reader is available, rather than every five seconds.
- Confirm fully replaced same-kind reward stacks instead of suppressing all changed amounts as OCR corrections.
- Show EXP reading age and actual reader status in Session.
- Live inspection confirmed level 29 to 30 HUD readings; accurate full pickup/kill comparison awaits the user's return from job advancement. Notice-derived mesos/kills remain estimates, not exact wallet or kill telemetry.

## 3.0.3 — Visible reward notices rejected by broad overlap guard
- Limit the blocked-notice check to the floating reward band (70–83% of game height), instead of rejecting any overlap from65–95%. Areas above this band remain masked before OCR.
- Regression covers a companion panel overlapping the upper scene while leaving actual notices visible.
- Live installed 3.0.2 session EXP rose224 exactly with the HUD; kills stayed0 while the broad guard rejected the log. User layout confirmed the actual notices were visible.
- Saved running_since is always null in snapshots; never infer live pause from that field alone.

## 3.0.4 — Read unoccluded reward rows
- Partial edge overlap now masks only covered pixels rather than disabling the entire reward reader. Fully covered reward band remains unavailable.
- Preserve notice continuity across empty partially masked reads to avoid recounting old messages.
- Report partial coverage explicitly. Live3.0.3 validation reproduced fresh HUD updates with0reward counts and unavailable status; narrow guard remained insufficient.

## 3.0.5 — Fresh high-confidence money notices
- Money notices with OCR confidence at least0.95 can credit once; weaker notices still require agreement across two reads.
- Handle observed received-to-receited OCR spelling. Live3.0.4 reader now shows rewards and kill events, but fast fading money notices missed the two-frame requirement.
- Full live accuracy remains under validation; no exact wallet or kill telemetry is available.

## 3.1.0 — Wallet net balance
- Optional automatic wallet OCR anchored to ITEM INVENTORY and MESOS, accepting one unambiguous high-confidence adjacent balance.
- Net balance replaces partial pickup totals; pauses rebaseline; historical comparisons handle wallet losses without double costs.
- Manual checkpoints and last-read age; clear requirement for visible inventory in upper-right of game.
- Live independent OCR read179029,179069,179103,179126,179152;123mesos difference. Packaged wallet fixture and installed UI still require final verification.

## 3.2.0 — Lower-right pickup notice mode
- Explicit notice source; inventory need not stay open.
- Geometry-aware matching uses surviving text rows to estimate scroll movement, avoiding inappropriate row matches after scroll.
-120ms post-read interval instead of450ms; low-confidence money still requires confirmation.
- Native UI, capture masking, repeated reward/scroll and saved OCR fixtures pass. Live accuracy remains to be measured; no exact-count claim.

## 3.3.0 — Automatic training context
- Separate background context reader for minimap, visible roster and monster level/name labels.
- Confirmed map changes update native location/GPS handling; stale or covered context is not reused as known data.
- Visible roster count drives explicitly estimated forecasts; unknown roster never assumes solo.
- Manual context override and retained observed species; multiple species do not silently pick one.
- Fixed Roman numeral map confusion and low-HP roster omission found during validation.

## 3.4.0 — Empirical personal yield and smoother counters
- Learn personal EXP/event from three HUD-correlated single reward events, including party bonus once.
- Reset/expire learned yield on context changes; never revive an old map's calibration.
- Unknown party size can use a validated personal yield; multiple visible species get separate formula estimates.
- Reuse counter widgets on normal EXP updates; preserve explicit manual settings.
- Focused model/native UI tests and synthetic stability checks; live accuracy remains to be compared.

## 3.5.0 — Reconcile delayed party notices
- Fixed an offline-reproduced bug that counted a delayed party bonus twice when the HUD became stale (9shownas11).
- Preserve notices ahead of unchanged HUD reads; reconcile them when HUD advances.
- Distinguish refinement of an old pending bonus from a new complete reward, avoiding swallowing the next gain.
- Net-loss and level-up boundaries covered, plus100seeded timing schedules. No live accuracy claim.

## 3.6.0 — Calibration across log-only polls
- Offline UI regression reproduced calibration starvation when all rewards arrive between HUD polls.
- Buffer newly credited reward totals until the next accepted HUD reading, with one-time consumption and context/5second expiry.
- Skip cross-level calibration samples; multiple rewards or mismatched totals remain rejected.
- Native callback regression now reaches personal gain9 from three asynchronous7+2reward events. Simulation only; no live accuracy claim.
