# Changelog

All notable, user-visible changes to the hintforge reader land here.

## Unreleased

### Collectible map: the shared-icon warning covers places (framework v141)

- `build_map.py` also warns when two kinds of place share an icon; before, it compared only item categories.

### Collectible map: an icon for every kind of thing (framework v138)

- `tools/collectible-map/`: each category and each kind of place takes an `icon` from the new `icons.json` (56 icons from game-icons.net, CC BY 3.0; the page's credit line names their authors). The map and the legend draw that icon in the category's colour with a dark outline, where every kind used to be a coloured circle or square. A square frame marks the same kind in a second state; places keep their diamond, now with an icon in it.
- Codes sit under the icons. Codes and place names that would cover a neighbour wait for a closer zoom, and a crowded map draws its icons smaller when zoomed out.
- `build_map.py` stops on an unknown icon or shape name, and warns about a kind with no icon and about two kinds that share one. A category without an `icon` still draws as a plain circle, so existing configs keep working.
- When the map picture is missing, the page says so and the build warns. Before, the browser's broken-image mark was stretched over the map.
- New optional `effects` block in `collectible_map.json`: a fixed fact shown in an item's detail, folded when it gives something away.
- `catalog_schema.md`: new "Icons" section.

### Turns close on the answer; saves are silent; headings are gated like claims (framework v137)

- `persona_universal.md`, `persistence.md` and `SKILL.md`: when tool calls follow a player's question, the last message of the turn carries the answer, never a report on the save. A save is mentioned only when it failed or the player asked for it.
- `persona_universal.md`: a heading, file title or filename takes the tier of the first tagged claim under it, and is said only when both dials cover that claim or the player already named the thing, knows it or opted in to hidden names.
- `persona_universal.md` and `SKILL.md`: "Probe before you deny" now includes the installed skills, and a lookup the reader can run itself is run, not offered.

### Resume recap covers only the live run; TTS docs name edge-tts as the only engine (framework v133)

- `persona_universal.md` "Runs" (new "Resume recap" paragraph) and `SKILL.md` session start: a "where was I" recap is built from `CHECKPOINT.md` alone. The reader opens a `runs/<name>.md` shelf only to carry out a switch the player asked for, and when other runs exist a recap at most names them, with no position, intent, timeline or inventory from a shelf unless the player asks about that run. Nothing else about runs changes.
- `os_compatibility.md` and `principles.md`: the read-aloud hook is `edge-tts` only (network required, no fallback engine); the earlier mention of Windows SAPI is removed.

### Each run of a game kept separate; launcher save key by full path (framework v121)

- New reader rule (`persona_universal.md`, "Runs"): when the player says they are starting over, the reader asks what to call the run, shelves the old run's player state (status, non-dial key decisions, session intent, inventory, position, timeline, play open threads) verbatim to `runs/<name>.md`, resets those parts, sets `run:` in `CHECKPOINT.md`, rebuilds the collectible map, and asks where the player is. Dials, player name, `game_window_process:`, `Corpus gap:` and `Unsaved finding:` entries and all guide knowledge carry over. "Go back to my <name> run" swaps back. A resume recap starts with the run name.
- `tools/collectible-map/build_map.py` builds the page for the guide's `run:` (its browser-storage key and every save-helper request carry the run). `tools/artifact-launcher/state_bridge.ps1` refuses (409) a read or write whose run is not the guide's live `run:`, so a map left open from an earlier run cannot write into the new one; the page says so. A guide with no `run:` line works as before. `test_state_bridge.ps1` and `test_item_codes.py` check it.
- `tools/artifact-launcher/build_index.ps1`: two declared pages with the same file name in different subfolders both get the save key; a bare-name declaration still covers a page in a subfolder when it is the only page with that name, and with two or more the build warns and gives neither the key; `.` and `..` in a declared path are resolved. New `test_build_index.ps1`.
- The save helper (`state_bridge.ps1`) matches a page by the same rule, so a page declared by its subfolder path (`maps/full_map.html`) now saves instead of being refused; `build_map.py` tells the helper the page's path under `artifacts/`, and an older page that sends only its file name still saves while it is the only page with that name.
- Each run's map marks have their own file, `runs/<run>/<declared path>` (for example `runs/Rebels/extract_tools/item_status.json`); the save helper picks the file from the run it checked and checks the run again just before writing, so a request from an earlier run can never write into the current run's file, and a switch copies or clears no marks. `build_map.py` reads the same file. A guide with no `run:` line keeps the declared file; on its first new run the reader moves that file to `runs/1/`.
- Run names are 1-32 letters, digits, `-` and `_`, never a Windows device name (`CON`, `NUL`, `COM1` ...; the helper and `build_map.py` refuse one too), and must not match the current run or any shelved run (ignoring case). A new run or switch-back first sets `run:` to `(switching <old> -> <new>)`, which the save helper refuses for every page, and writes the reset parts and the final `run:` in one save; a session that finds the fence finishes the switch or rolls it back.
- The save helper accepts any declared page path the launcher lists, including spaces and accented letters (it decodes the read request as UTF-8 itself); the page encodes its path in the request.
- A one-entry `artifacts.json` list is read under PowerShell 7 as under Windows PowerShell 5.1, in both the launcher index and the save helper (PowerShell 7 had read no entries). Both test files run under both shells.

### Launcher save key goes by path, not file name (framework v120)

- `tools/artifact-launcher/build_index.ps1` gives a page the save key only when its path under `artifacts/` matches the manifest entry that declares `"writes_state"`. Before, the match was by file name alone, so a same-named page in another subfolder of `artifacts/` also got the key.

### Honest marks outside the launcher; map builds with no positioned items (framework v113)

- The collectible map opened without the launcher (a double-click in the everyday browser) now says its marks stay in this browser only and must be ticked again inside the artifact launcher. The launcher runs in its own browser profile, so it never sees those marks; the old message implied they would be sent. `test_map.py` checks the wording.
- `build_map.py`: a view fitted to the items (`items_pad`) falls back to the whole picture when no item has a position, instead of stopping the build. `test_item_codes.py` builds a page from a catalog with no positions.

### Save helper hardening and collectible map fixes (framework v112)

- The save helper (`tools/artifact-launcher/state_bridge.ps1`) makes a random token each time it starts and refuses any request without it. A file page's `Origin: null` is no longer enough, since a sandboxed frame on any web page sends the same value. The launcher starts the helper first, opens the launcher page with the token, and the launcher page passes it only to artifacts whose guide declares `"writes_state"`. A map opened any other way keeps its marks in the browser and says so.
- The helper accepts only a JSON `true` or `false` for `taken`; the string `"false"`, `null` or a missing value is refused instead of being read as a mark.
- The launcher runs in its own browser profile and hands it to the helper, so the helper exits when the launcher window closes instead of running for 24 hours. New `test_state_bridge.ps1` checks the token, the `taken` type and the exit on close against a throwaway guide.
- The collectible map keeps the helper's last confirmed marks in browser storage, so a map reopened while the helper is not running still shows them (used only when at least as new as the marks built into the page). `test_map.py` checks this offline reopen and takes `--bridge-token` for its live re-read mode.
- `item_codes.py`: a `lng`/`lat` catalog item with no position gets a code and a list row instead of stopping the build, as `catalog_schema.md` promised; new `test_item_codes.py`.
- A reported pickup is saved to `item_status.json` without a commit; git stays the player's.

### Live collectible map tool (framework v111)

- New `tools/collectible-map/`: `build_map.py` builds a guide's `artifacts/full_map.html` from its `extract_tools/` catalog, status and config files; `item_codes.py` gives every item a short code (letter + number); `test_map.py` checks the page in a headless browser (list keeps its scroll through zoom, dot click selects without marking, list tick marks); `catalog_schema.md` documents the fields; `fetch_tiles.py` assembles a base picture from map tiles when a guide has none.
- The artifact launcher now also starts a hidden save helper (`state_bridge.ps1`; `-NoBridge` to skip). It writes "taken" marks only into a file a guide declares with `"writes_state"` in `artifacts/artifacts.json`, refuses requests from web pages on other sites, and stops after 24 hours.
- New reader rule: a pickup reported by code or description in a guide with `extract_tools/item_status.json` is added to `taken` with a one-line reply (code, grid cell, what it is); a question in the same message is answered first. The open page re-reads the file; it is never rebuilt for a mark.
- Corpus versions 1-6 remain supported; no format change.

### Install doc points at the builder's reader safeguard (framework v110)

- The Claude Code install doc now says the builder's setup can add a safeguard to a guide folder that makes the AI load the reader before reading guide files. No reader behavior change.

### Web findings are saved and read back; game-window screenshots (framework v109)

- Saving a source-supported web finding is now required. After the chat answer, the reader writes the finding to its topic file in the corpus's claim format, then reads the file back and confirms the fact, source, confidence and spoiler tags are all there. A new `persistence.md` holds the procedure. Turn priority no longer calls saving optional: a long turn may defer a save but not drop it, and the close reconciles every finding used.
- A save that cannot complete is reported in one sentence and recorded as an `Unsaved finding:` entry in `CHECKPOINT.md` Open threads, worded without gated detail; the next session reconciles it after the current question. "Don't save this" leaves no fact and no entry. Empty or contradictory searches still go to `limitations.md`.
- New Windows-only screenshot tool in `tools/screenshot/`: `capture.ps1` copies the game's window through a one-time task in the player's desktop session with a hidden console, refuses a missing, minimized or all-black window instead of returning the desktop, and lists candidate windows; `markup.ps1` circles and labels spots. Setup in `docs/screenshot.md`.
- Screenshots happen only when the player asks. The game's program name is found on the first request and saved to `CHECKPOINT.md` `game_window_process:`; the player is asked once only when several windows could be the game. Markup happens on request or when a report names a spot.
- Corpus versions 1-6 remain supported; no format change.

### Session-close ref line and current capture values (framework v107)

- When the guide folder is under git, the reader's CHECKPOINT close ends with one `HF-CLOSE-REF {...}` line: branch, commit and a count of uncommitted files, never file names. The reader never commits, stashes or switches branches to produce it; a folder without git emits nothing.
- The compatibility note's `capture-method` list now includes `mediawiki_parse` and the new `browser_fetch`. The value stays audit metadata the persona never recites.
- README: the reader does not check corpus version at session start; the doctor procedure compares versions. The game-content issue link now points at the org's repository list.
- Corpus versions 1-6 remain supported; no format change.

### Only chat counts as the answer, on every turn (framework v106)

- Turn priority rank 1 (ANSWER) now carries the test that only chat counts: a question answered in thinking, a tool result, a file, an artifact or a save notice ("Saved to `<file>`") remains unanswered until its answer appears in chat. The queued-question recovery rule now points to rank 1 for this test instead of holding its own copy, so the rule covers questions asked at the start of a turn as well as queued ones.
- Corpus versions 1-6 remain supported; no format change. This written rule does not claim live model adherence.

### Immediate focused search after a guide miss (framework v105)

- After checking the guide, the reader states any missing answer and immediately searches online in the same turn. A game question authorizes its focused lookup; total, partial, navigation and named-property gaps no longer wait for a second request. An explicit no-web instruction is honored.
- Covered answers still come from the guide. Web findings are source-cited, filtered through the active spoiler dials, answered in chat and then persisted with the existing claim tags. Companion-tool links and requests for screenshots do not replace the lookup.
- Focused lookups normally use 1-2 source fetches. Heavy research retains its opt-in and cost-disclosure rules. Corpus versions 1-6 remain supported with no format change. This supersedes the search-acceptance behavior recorded for framework v103 below.

### Shorter reader entrypoint with explicit load routes and turn recovery (framework v103)

- Compatibility detail moves to `corpus_compatibility.md`, read before version-specific processing; lookahead storage/refresh detail moves to `lookahead_cache.md`, read on navigation turns and wrap. Mandatory startup reads of persona and principles remain. Graph-free corpora do not invent graph warnings or caches, and warnings never name unreached locations.
- Corpus reads remain mandatory each turn. Gap search waits for acceptance, including both navigation fallbacks; covered content is answered first. Reader writes may revise or restructure within the existing format/tag contract, after the answer.
- Recover queued questions into visible chat before side effects, keep requested live-play side tasks quiet, and establish raw save-field meaning separately from spoiler clearance before deriving numbers. Companion-tool links preserve coverage uncertainty and wider-spoiler warnings.
- A player may explicitly request a finite local helper for the current play session; no self-starting, recurring, external-service or later model work is authorized. Re-read CHECKPOINT before writing and disclose non-default checkout scope.

**Compatibility.** Corpus versions 1-6 remain supported; no format change. Install verification distinguishes first-session dial confirmation from returning-session saved settings. These written rules do not claim live model adherence.


### Gated content needs two signals, and the gate covers every surface (framework v97)

**Reader changes.** In `.agents/skills/hintforge-reader/persona_universal.md`, next to the default-deny clause: gated-class content (spoiler-tiered claims, story, late-game, identity reveals) is delivered only when a content match AND a player-originated signal are both present. The signal is a question naming the entity, a stated "I already know", or a spoiler dial set at session start that covers the tier. The gate now names every surface the reader can read (corpus files, raw save data, web results, pasted screenshots); a surface it was never taught counts as a leak path, not a safe path.

**Docs.** `README.md` and `docs/artifact-launcher.md` now tell Linux and macOS users to build the index with `build_index.ps1` under PowerShell 7 and open `index.html` directly; `launch.ps1` (the Chrome/Edge app window) is Windows-only and was previously documented as working on any platform.

**Compatibility.** No corpus-format change; this is a runtime-behaviour rule.

### Initiative on both sides, properties are looked up not guessed, and the reader says which branch it is writing to (framework v96)

**Reader changes.** All in `.agents/skills/hintforge-reader/persona_universal.md`.

- **New "Initiative" section, deliberately two-sided.** Everything else in this file is written for a player *pulling* content, and the one strong initiative rule points at offering (the mandatory gap-offer), which left the dial mis-set in both directions at once. Two rules now sit on it. *Finish the task you were given:* when the player asks for something that takes several steps, do all of them; offering back a step you can obviously do costs the player a turn to say the yes that was already implied. *Anything irreversible or outward-facing needs an explicit go-ahead, every time:* publishing, sharing, sending, deleting, overwriting a file you did not just create -- ask, and wait. **A pattern is not permission.** The dividing line is whether the action sits inside what was asked and is undoable. The section states explicitly what it does not touch: the mandatory gap-offer, player-pull on game content, and the rule against recording a decision on the player's behalf all stand unchanged.
- **New rule: a named thing's properties are a lookup, not an inference.** What something *is* -- its class, tier, role, the stat it scales off, what it does -- may not be derived from its name, from the company it keeps in a list, from the shape of its icon, or from what similar things usually are. Those are resemblances, not readings. Unread means unclassified, said plainly, with the offer to go and find out and a write-back to the corpus afterwards. This is the counterpart of the existing availability rule: that one forbids claiming a fact about the player's screen you cannot see; this one forbids claiming a fact about the game you have not opened.
- **New rule: say where your writes are actually landing.** A guide folder can be open on a side branch or in a secondary checkout, where every write is real, every push succeeds, and nothing reaches the copy the next session and the published guide read. The reader now resolves the branch once at orientation and names a non-default one in its first message, and it may not claim canonical completion ("fixed", "done", "pushed", "it's live") from such a branch -- those claims get scoped, and the merge is named as the outstanding step. The same rule covers a second trap: a relative path that appears to be missing inside a secondary checkout is evidence about the checkout first, never grounds for concluding the file is absent from the machine, and never something to write into the corpus.

**Compatibility.** No corpus-format change; v1-v6 corpora are unaffected. These are runtime-behavior rules.

### Artifact launcher -- every guide's interactive artifacts in one local window

**New tool.** `.agents/skills/hintforge-reader/tools/artifact-launcher/` -- a local page that scans `<guides-root>/<guide>/artifacts/**/*.html` and lists every artifact across every guide you own, grouped by guide with sub-groups per subfolder, searchable, sortable by name / newest / type. Tabs hold one live frame per open artifact, so switching away from a planner you loaded a save into and back does not reload it. Spoiler class and staleness are read from each guide's `artifacts.json`; an artifact missing from the manifest is still listed rather than hidden. The list collapses to an icon rail (`Ctrl+B`) and a focus mode (`F`) gives the artifact the whole window; pins, tabs and layout persist between launches.

Build it with `build_index.ps1` (Windows PowerShell 5.1 or PowerShell 7), open it with `launch.ps1` in a Chromium app window, and optionally install a desktop shortcut on Windows with `install_shortcut.ps1`. It points itself at your guides by looking for the folder whose children contain `artifacts/`, overridable with `-GuidesRoot` or a `guides_root.txt` beside the script. It reads your files and never writes to them; nothing leaves the machine.

Docs: [`docs/artifact-launcher.md`](docs/artifact-launcher.md). `SKILL.md` gains a short section so the reader can point a player at it, with the caveat that it is player-facing and not part of any answer path.

### Reader keeps the corpus current -- it now writes web-found answers back into the guide

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- new "Persist what you find" subsection in the Contract. When a web search or fetch answers a question the corpus did not cover, the reader writes the finding into the matching corpus file (correct vector, the corpus's own `_source:` / `confidence:` / tier / `spoiler:` claim tags, spoiler tier judged conservatively) instead of leaving it only in chat, so the same gap is not re-researched every session. It adds content under new headings; it does not restructure the corpus, change the format contract, or run a full ingestion pass. It does not prompt for permission to save a fact the player just asked for; an explicit "don't save this" is honored.
- `.agents/skills/hintforge-reader/SKILL.md` -- "What this skill does NOT do" reworded: the reader no longer disclaims *modifying* a corpus (the line that made it refuse to persist findings). It still does not create or scaffold a new corpus, run the setup wizard or research cascades, restructure the format, or commit/push.
- `.agents/skills/hintforge-reader/principles.md` -- Principle 13 ("Token-aware execution") now states that per-question findings are persisted back into the corpus, pointing to the Contract rule.

**Compatibility.** No corpus-format change; v1-v6 corpora are unaffected. This is a runtime-behavior change (the reader now writes found facts into the guide). Reader-written claims carry provisional-grade provenance that a later `doctor` / ingestion pass can normalize; nothing a reader adds changes the format contract or rewrites an existing section.

### Self-activation clause + broadened activation triggers -- the reader must be loaded before answering game content

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- new "Self-activation" subsection in the Contract section. A guide-folder session must not answer a game-content question without the reader contract active; if it is about to read or answer from corpus content as a generic assistant with the skill inactive, it stops and invokes `hintforge-reader` first. This is the binding, platform-neutral statement of the activation requirement that per-platform enforcement (per-folder auto-load shims, and on hosts with a pre-read gate, a block on the first corpus read) points back to.
- `.agents/skills/hintforge-reader/SKILL.md` -- `description` and the Activation intent list broadened to cover resume / save-state / "pick up where I left off" / "boot up the game" / "load my save" / "hintforge read" openers. These previously failed to match the description reliably, so a resume-style opener could land in a session where the skill never activated.
- `.agents/skills/hintforge-reader/principles.md` -- new Principle 17, a pointer to the Contract self-activation clause (no unique authority; the binding rule stays single-sourced in `SKILL.md`).

**Compatibility.** No corpus-format change; v1-v6 corpora are unaffected. This tightens *activation* (whether the skill loads at all), not runtime routing, dials, persona, or lookahead.

### `MAX_SUPPORTED_CORE: 5 → 6` -- v6 corpora carry no required `CLAUDE.md`; detect on neutral markers; source harness facts from neutral homes

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- `MAX_SUPPORTED_CORE` bumped 5 → 6. Session-start step 1 (detection) no longer keys on `CLAUDE.md`: it detects on the five always-present marker files (`CHECKPOINT.md`, `controls.md`, `settings.md`, `limitations.md`, `warning_tiers.md`), back-compatible across v1-v6 since those appear in every version. Session-start step 2 reads `CLAUDE.md` only if present (the v1-v5 harness file); on v6 it sources platform from the `## Hintforge manifest` block, persona from `persona.md`, and tiers from `CHECKPOINT.md` instead. New "v6 specifics this reader handles" paragraph; the version-mismatch enumeration is extended through v5.

**Compatibility.** v1-v5 corpora are unaffected -- the reader still reads a present `CLAUDE.md` as the harness file on those versions (`MIN_SUPPORTED_CORE: 1`). v6 corpora (built by builder v70+) carry no required `CLAUDE.md`; any `CLAUDE.md` / `AGENTS.md` present is an optional host shim the reader does not read as corpus data. See the builder CHANGELOG's matching `corpus-core-version: 6` entry for the format change and the doctor migration path.

### Gap-offer is mandatory whenever the reader admits a gap

- `.agents/skills/hintforge-reader/SKILL.md` -- new "The gap-offer is mandatory, not optional" subsection in the Contract section. Refusal and web-search offer ship as one turn, not two. Covers total gaps (no relevant file) and partial gaps (file exists but lacks the specific detail).
- `.agents/skills/hintforge-reader/persona_universal.md` -- Research cascade step 3: "THEN web-search" -> "**offer to web-search**" with pointer to the SKILL.md mandate. New step 5 for partial gaps. New trailing paragraph rules out the inverse failure (admit-gap-without-offer) symmetrically.

### Lookahead lazy + cached -- defer zone-graph walk from session start to nav-relevant turn / wrap (no corpus-version bump)

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- session-start step 5 now also reads the nested `lookahead_cache` block from `CHECKPOINT.md` alongside `player_position` (free; same Read). Step 6 rewritten: **do NOT walk the zone graph at session start.** New "Lookahead caching" section documents the cache shape (`computed_at_position`, `computed_at`, `next_gates`, `pnr_warnings`, `notes`), the freshness rule (fresh when `computed_at_position == last_known_gate`), when the walk runs (session start = never; first nav-relevant turn = use cache if fresh, else compute on demand and hold in session memory; `checkpoint`/wrap = refresh the cache and write back to CHECKPOINT), the definition of nav-relevant (nav-class question, destination naming, or movement signal -- not item / enemy / puzzle / lore / corpus-maintenance turns), and the PNR-fires-regardless-of-spoiler-tier rule as a consent floor (tier modulates the *detail* of the warning, not whether it fires).
- `.agents/skills/hintforge-reader/persona_universal.md` -- Rule 2 (Lookahead warnings) rewritten to match: lazy on nav-relevant turn, cache-aware, walk amortized to `checkpoint`/wrap. The v4 achievement-PoNR extension inherits the same lazy-cached trigger.
- `README.md` -- "Lookahead warnings" capability bullet updated to describe on-demand surfacing rather than session-start volunteering. New "Two habits that make sessions faster" section: end sessions with "checkpoint" so wrap pre-computes the next session's lookahead; state position when it changes so routing stays grounded.

**Reasoning.**

- **Why lazy.** Eager session-start lookahead reads `nav/architecture.md` plus N zone files before the player has asked anything. Observation-log evidence from a real playtest (a 5-minute check-in where the player's first message was *"what the fuck are you reading, let's go"*) shows the orientation cost is highly visible on short sessions even though it amortizes invisibly on long ones. Most sessions open with an item / enemy / puzzle / lookup question; deferring the walk to nav-relevant turns means non-nav sessions never pay the cost.
- **Why cached, not just lazy.** Pure-lazy means the first nav-relevant turn pays the full walk cost. Caching at `checkpoint`/wrap moves that cost to the end of the previous session where it amortizes against the whole session's turns, so the next session's first nav turn is also fast.
- **Why PNR fires regardless of tier.** PNR warnings are a consent floor, not a tactical reveal. Silently letting a tier-0 player walk through a one-way door is the worse failure mode -- the tier dial is about how much *tactical* spoiler the player wants, not whether they want to be told about irrevocable decisions. Tier modulates the *detail* of the warning (low: "next gate is one-way -- finish anything missable here first"; high: "next gate is one-way and locks zone X, side-quest Y, dialogue Z") rather than whether it fires.

**Compatibility.** Works against all supported corpus versions (v1-v4). CHECKPOINTs that lack the `lookahead_cache` block read normally -- the reader treats absence as "stale, recompute on first nav-relevant turn." The optimization is opt-in per corpus: maintainers who want fast session entry on an existing guide add the empty block under `player_position`, then the next `checkpoint`/wrap populates it. New guides scaffolded by a v4-or-later builder carry the block from creation (see the builder CHANGELOG's matching entry). No corpus-core-version bump because the CHECKPOINT shape is not part of the corpus-core contract.

### `MAX_SUPPORTED_CORE: 4 → 5` -- handle v5 corpora; route entity-class queries through `<class>/<entity-id>.md`; named-hostile-NPC priority rule

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- `MAX_SUPPORTED_CORE` bumped from `4` to `5`. `MIN_SUPPORTED_CORE` remains `1`; this reader handles v1, v2, v3, v4, and v5 corpora without warning. New "v5 specifics this reader handles" paragraph added below the v4 specifics block, covering: (a) the three new claim-level overlay fields (`entity:`, `entity-hidden:`, `entity-status:`); (b) the per-class aggregation contract (`<class>/<entity-id>.md` files built under `npcs/`, `factions/`, `crew/`, and `reputation/` from entity-tagged claims); (c) the named-hostile-NPC priority rule (read entity file first, follow back-pointers to `mechanics.md` for combat granularity only on explicit ask); (d) hidden-entity heading gating below `progression`-tier with explicit-opt-in unlock, parallel to hidden achievements; (e) the `enemies/` retirement and how the reader continues to read unmigrated v4 corpora that still have `enemies/` folders normally. Version-mismatch behavior text updated to include v4 in the inside-range list and to note skipping entity-class routing on v1-v4 corpora.
- `.agents/skills/hintforge-reader/persona_universal.md` -- Rule 1 (Routing) extended with the entity-class routing rule, the named-hostile-NPC priority rule, and the hidden-entity tier-gating rule, parallel to the existing achievement-class routing clause. Falls through to normal Rule 1 behavior when the relevant `<class>/<entity-id>.md` is absent or at scaffold with the honest empty-statement.

**Reasoning.**

- **Why entity files take routing priority over per-axis files.** Entity-shaped queries ("tell me about <name>", "how does <faction> feel about me", "what's <NPC>'s phase 2") express an entity-centric mental model the player carries across sessions. Answering by walking five per-axis files (nav, item, mechanic, missable, achievement) and synthesizing produces inconsistent answers, costs context, and pays a query-time synthesis tax every time. The entity file is the synthesized result; routing to it first matches the player's mental model with the corpus's storage shape.
- **Why named-hostile-NPC priority specifically.** Two destinations carry hostile-NPC content at v5: the entity file (`npcs/<id>.md`, with player-facing synthesis) and `mechanics.md` (with generic-mob combat granularity reachable via the `enemy` vector). Without a priority rule, the reader could open either first; the player-facing synthesis is the better answer for nearly all queries. The back-pointer chain from entity file to mechanics handles the rare case where the player wants the granular combat data.
- **Why no warning fires for v1-v4 corpora.** v1 through v4 stay inside the supported range (`MIN=1`). The reader simply skips entity-class routing on those versions and falls through to normal Rule 1 behavior. For unmigrated v4 corpora that still carry an `enemies/` folder, the reader reads the folder as a per-zone enemy file collection -- the v4-to-v5 builder migration handles the rename at next ingestion, not the reader.

**Compatibility matrix.**

| Corpus version | Reader behavior |
|---|---|
| v1 (`corpus-core-version: 1`) | Read normally; skip `capture-method` lookups; skip game-version session-start surface; no achievement routing; no entity routing. No warning. |
| v2 (`corpus-core-version: 2`) | Read normally; parse `capture-method` silently; skip game-version session-start surface; no achievement routing; no entity routing. No warning. |
| v3 (`corpus-core-version: 3`) | Read normally; parse `capture-method` silently; surface game-version manifest fields; no achievement routing; no entity routing. No warning. |
| v4 (`corpus-core-version: 4`) | Read normally; full v4 behavior (achievement-class routing through `achievements.md`, Rule 2 lookahead extension for unresolved-achievement PoNRs); no entity routing. If a legacy `enemies/` folder is present (pre-v5 migration), read its files as per-zone enemy file collection. No warning. |
| v5 (`corpus-core-version: 5`) | Read normally; full v5 behavior (entity-class routing through `<class>/<entity-id>.md`, named-hostile-NPC priority rule, hidden-entity heading gating). Class folders `npcs/`, `factions/`, `crew/`, `reputation/` are recognized; legacy `enemies/` folder is not expected and would indicate an incomplete migration. No warning. |
| v6+ (any future bump) | Read with the "newer Hintforge format than I fully understand" warning at session start. |
| Pre-manifest corpus (no `## Hintforge manifest` section in `nav/architecture.md`) | Fall back to filesystem listing for vector extensions per SKILL.md "Session-start behavior" step 3. |

### `MAX_SUPPORTED_CORE: 3 → 4` -- handle v4 corpora; route achievement-class queries through `achievements.md`; extend Rule 2 lookahead for achievement PoNRs

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- `MAX_SUPPORTED_CORE` bumped from `3` to `4`. `MIN_SUPPORTED_CORE` remains `1`; this reader handles v1, v2, v3, and v4 corpora without warning. v4-specific guidance added: treat `achievements.md` as the first stop for any achievement-class query (player names a specific achievement, asks "what am I about to miss," asks "did I get the X achievement"); follow each matching entry's `vector-binding` to the canonical claim home for full trigger detail. Hidden achievements (`achievement-hidden: yes`) keep their entire heading gated below `progression`-tier (enemy-tier 1); explicit opt-in ("show me the hidden achievements") unlocks them for the session. Session-start corpus discovery note updated: at v4+ the universal core also includes `achievements.md` at corpus root; absence on older corpora is treated as "no achievement tracking in this corpus" rather than as an error.
- `.agents/skills/hintforge-reader/persona_universal.md` -- Rule 1 (Routing) extended with the achievement-class routing rule (achievements.md first, then `vector-binding`). Rule 2 (Lookahead warnings) extended with achievement-PoNR as a fireable condition: when `last_known_gate` is within N gates of a `ponr-window` for an unresolved achievement (read save-watcher state if present, otherwise CHECKPOINT open threads), fire a tier-appropriate warning on the same discipline as zone-graph PoNRs. Hidden-achievement spoiler-safe phrasing: describe the missability without naming the achievement when `achievement-hidden: yes` and the player's tier is below `progression`.

**Compatibility matrix.**

| Corpus version | Reader behavior |
|---|---|
| v1 (`corpus-core-version: 1`) | Read normally; skip `capture-method` lookups; skip game-version session-start surface; no achievement routing. No warning. |
| v2 (`corpus-core-version: 2`) | Read normally; parse `capture-method` silently; skip game-version session-start surface; no achievement routing. No warning. |
| v3 (`corpus-core-version: 3`) | Read normally; parse `capture-method` silently; surface game-version manifest fields; no achievement routing. No warning. |
| v4 (`corpus-core-version: 4`) | Read normally; full v4 behavior (achievement-class routing through `achievements.md`, Rule 2 lookahead extension for unresolved-achievement PoNRs, hidden-flag heading gating). No warning. |
| v5+ (any future bump) | Read with the "newer Hintforge format than I fully understand" warning at session start. |
| Pre-manifest corpus (no `## Hintforge manifest` section in `nav/architecture.md`) | Fall back to filesystem listing for vector extensions per SKILL.md "Session-start behavior" step 3. |

### `MAX_SUPPORTED_CORE: 2 → 3` -- surface game-version manifest fields at session start; never update the manifest

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- `MAX_SUPPORTED_CORE` bumped from `2` to `3`. `MIN_SUPPORTED_CORE` remains `1`; this reader handles v1, v2, and v3 corpora without warning. v3-specific guidance added: read three new required manifest fields from `nav/architecture.md` (`game-version`, `game-version-platform`, `game-version-as-of`) and surface them in the session-start opening preamble as a passive drift-detection prompt. If the player declares drift during the session, cache it in session memory and prepend a one-line drift warning to subsequent version-sensitive answers. The reader **never updates the manifest**: it is a build-time snapshot, and corpus rev-bumps remain a builder-side action (re-running setup, or maintainer hand-edit). Reader may volunteer one reconfirmation prompt per session on version-sensitive questions when the player has not yet declared drift; do not nag. v1/v2 corpora lacking the game-version-* fields read silently -- skip the session-start surface line; the corpus is honestly inside the supported range.

**Compatibility matrix.**

| Corpus version | Reader behavior |
|---|---|
| v1 (`corpus-core-version: 1`) | Read normally; skip `capture-method` lookups; skip game-version session-start surface. No warning. |
| v2 (`corpus-core-version: 2`) | Read normally; parse `capture-method` silently; skip game-version session-start surface. No warning. |
| v3 (`corpus-core-version: 3`) | Read normally; parse `capture-method` silently; surface `game-version` + `game-version-platform` + `game-version-as-of` in session-start preamble; cache player-declared drift; prepend drift warnings to version-sensitive answers when drift declared. No warning. |
| v4+ (any future bump) | Read with the "newer Hintforge format than I fully understand" warning at session start. |
| Pre-manifest corpus (no `## Hintforge manifest` section in `nav/architecture.md`) | Fall back to filesystem listing for vector extensions per SKILL.md "Session-start behavior" step 3. |

### `MAX_SUPPORTED_CORE: 1 → 2` -- accept v2 corpora; parse `capture-method` silently

**Reader changes.**

- `.agents/skills/hintforge-reader/SKILL.md` -- `MAX_SUPPORTED_CORE` bumped from `1` to `2`. `MIN_SUPPORTED_CORE` remains `1`; this reader handles both v1 and v2 corpora without warning. v2-specific guidance added: the new required `capture-method` field on claims (value vocabulary `web_fetch | special_export | breezewiki | archive_ph | manual_paste`) is parsed silently and not surfaced in persona output. The field exists for corpus audit; the persona does not recite it. v1 corpora are read by skipping `capture-method` lookups.

**Compatibility matrix.**

| Corpus version | Reader behavior |
|---|---|
| v1 (`corpus-core-version: 1`) | Read normally; skip `capture-method` lookups. No warning. |
| v2 (`corpus-core-version: 2`) | Read normally; parse `capture-method` silently. No warning. |
| v3+ (any future bump) | Read with the "newer Hintforge format than I fully understand" warning at session start. |
| Pre-manifest corpus (no `## Hintforge manifest` section in `nav/architecture.md`) | Fall back to filesystem listing for vector extensions per SKILL.md "Session-start behavior" step 3. |

### Conventions established by this entry

First real CHANGELOG entry. Format mirrors the builder's matching entry: heading names the version range that moved, Reader section describes the changes, plus a compatibility matrix for the version transitions this reader spans. Persona iteration, prose edits, and other non-format-breaking work continue to NOT require a changelog entry.
