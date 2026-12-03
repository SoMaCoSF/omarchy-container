# Container — somacomarchy.container

The one panel container for the Somacomarchy fleet
(SOM-DOC-11054; built as SOM-DOC-11056). Every admitted
surface renders as content inside this window under a common
header: a switcher of admitted instances, the displayed
instance's panel id and session UUID, and the container verbs
— Capture, Detach, Duplicate, Close — plus a docked
conversation box bound to the displayed instance.

A surface instance exists only by **admission**: the container
reads the surface's registration (`chat-surface.json`),
checks its `container` section, enforces its declared
capability ceiling (an over-request is refused and receipted,
never clamped), and mints the **session UUID** itself —
PROVISIONAL ids under the K1 gate. Instances persist; the
container reopens as it was left.

Every receipt the container writes carries its session UUID
as a pullable field, so a session is a recordable thing:
`bin/container-state session <uuid>` reads the session's
whole timeline (admission, switches, captures, detaches,
asks, closes) back from the record log — a read, never a
re-execution.

## Install

```
omarchy plugin add https://github.com/SoMaCoSF/omarchy-container --enable
```

Then summon it: `omarchy-shell somacomarchy.container open`,
the bar widget, or `omarchy-shell shell toggle
somacomarchy.container`.

## Surfaces in v1

- **Conversation** (somacomarchy.conversation ≥ 0.4.2) and
  **Preflight** (somacomarchy.preflight ≥ 0.2.3) declare
  container sections and are admissible. Any other plugin is
  listed in the container's State view with the reason it is
  not admitted — stated, never an error.
- **Since v0.2.0 the switcher is the God's View**: it merges
  the shipped fleet index (`fleet.json`, refreshed per
  release) with the local plugins-dir scan and shows every
  panel with its state — admitted, registered,
  installed-unregistered (greyed, reason named),
  not-installed (greyed), package-route (named, never a
  plugin-add offer). Third-party plugins on the box appear
  as installed-unregistered with "no registration published"
  as their reason's substance. Selecting a greyed row acts:
  a not-installed row runs its `omarchy plugin add` in a
  terminal; an installed-unregistered row whose published
  repo carries a registration runs that plugin's own update
  verb. The selection is the tap — nothing runs on its own.
  Settings and Docs are their own seats in the panel;
  State keeps identity, instances, the fleet states,
  records, and the session lookup. Since v0.3.1 the
  God's View is its own Fleet seat beside Content and
  State: the whole fleet rendered as a board — each row
  its state, its version pair where known, and its act
  as a real button (Install / Update / Admit / Open
  through `bin/container-fleet act`, receipted), or the
  why-not stated where no act exists. The board
  refreshes when shown and after an act returns; the
  seats take `Ctrl+Alt+Shift+1-5` in declared order.
  Since v0.3.2 a generic open — the bar's panels entry,
  the door — lands on that Fleet seat (no invocation
  carries a target instance), and the header's text
  carries layout discipline (capped chips, a floored
  single-line identity, a height-capped header row) so
  header text can never push the seats out of the
  window. Since v0.4.0 the strip also hosts the
  single-file QML widget format (§11 W10–W14): a
  `widgets` entry may name one QML file in the declaring
  tree, written against the harvested contract's
  portable subset and hosted with the center superset —
  the file's face renders beside the readings, and a
  broken or nonconforming file renders its error on its
  own chip. Since v0.4.1 the switcher is hand-rolled —
  a toggle button in the header and its list in the
  layout, each row carrying its act as a button; no
  popup window exists anywhere in the switcher (the
  v0.3.2 device defect), the Settings capture-kind
  picker is toggle buttons likewise, and the seats,
  the header verbs, and the strip carry the floors and
  the cap the fleet's offscreen QML rig verified by
  rendering this panel before it shipped.
- Since v0.5.0 the container is the registrar for the
  capability form (§12): a widget — a reading or a
  single-file QML widget — may be composed into a
  capability, a sealed composition declared in a
  surface's `container.agentCapabilities` or in this
  tree's `capabilities.json` under a UUID-shaped
  PROVISIONAL capabilityId (K1). An agent invokes a
  capability as one unit under one invocation receipt
  when an operator-issued manifest grants it; the
  manifest is the agent's entire authority for the
  lane, resolution happens at every invocation against
  the registry as it stands (`bin/container-capability`),
  each sub-act is receipted as a child of the
  invocation — an act of the capability, never of the
  agent — and a composed widget is not addressable
  outside its capability. A capability's effective
  class is the max of its declared class and its
  parts' (clean / gated), computed at registration; a
  gated invocation requires a human present.
- Since v0.5.1 the header runs under a hard budget:
  a fixed allocation order (hex mark, switcher, the
  surface verbs, the strip, the identity, the container
  verbs — Keys, then Close last) with the strip's width
  bound to what the never-shed allocations leave, so
  the verbs are on the row at every window width and
  the identity elides instead of clipping. The strip
  also dedupes: a reading a single-file widget carries
  renders on that file's face only, never also as a
  declared chip (one reading, one face). The Fleet
  board and the switcher list wrap inside their own
  width at narrow widths. After v0.5.1 the header is
  closed — future header changes require a founder
  order (BUILD.md records the freeze).
- A surface becomes admissible by adding a `container`
  section to its registration: a content component (a
  windowless QML Item in its own tree), capabilities from the
  closed set (capture, detach, duplicate, artifacts, chat),
  optional artifact declarations, optional key declarations.

## Pieces

- `Panel.qml` — the container window: header + switcher, the
  content Loader (OPEN-6: true content hosting by absolute
  file path into the surface's tree, with a `containerContext`
  handoff), the artifact door, the docked conversation box,
  the State view, and the keyboard shortcuts popup (global
  map from `keys.json` + the displayed panel's declared map).
- `Service.qml` — the IPC target `somacomarchy.container` and
  the warm probe. `BarWidget.qml` — the open-instance count.
- `bin/container-admit` — admission and close (the only
  instance-state writers besides the display act).
- `bin/container-state` — settings, the display act, and the
  session timeline read.
- `bin/container-probe` — one JSON object with everything the
  panel renders. `bin/container-capture` — the Omasnap route,
  delegated to the conversation surface's capture verb.
  `bin/container-artifacts` — the artifact door.
  `bin/container-receipt` — receipts for non-state acts.
  `bin/container-docs` — the Docs seat.
  `bin/container-update-check` / `bin/container-update` — the
  fleet update contract (SOM-DOC-11016) against this repo.
  `bin/container-capability` — the capability resolver
  (since v0.5.0, §12): the registry (`list`), an agent's
  grants (`manifest`), manifest issuance (`issue`), and
  invocation (`invoke`, plus the `invoke-widget`
  encapsulation refusal and `mint`). `capabilities.json`
  — this tree's own capability declarations, beside
  `widgets.json`.
- `keys.json` — the global keymap, declared as data.
- `WidgetFile.qml` — the file-form widget host (since
  v0.4.0, §11 W10–W14): loads one declared QML file's
  text under a strip chip, injects the panel's center
  (the portable subset exact — `opened`, `foreground`,
  `accent`, `fontFamily`, `textFamily`, `openUrl` —
  plus our `surface` / `sessionUuid` / `readings`
  extensions), and renders the file's face or its error.
- `widgets/` — this tree's widget files: `fleet-state.qml`
  (ours, declared in `widgets.json`) and upstream's
  `weather.qml` / `KLang.qml`, unmodified (MIT,
  © 2026 kosmosoid) as the compatibility proof —
  provenance in `widgets/README.md`.
- `tests/test_container.py` — the suite (41 tests),
  including the loader harness
  (`tests/widget_harness.py`) that loads real widget
  files through `WidgetFile.qml` under the qml-rig.

State lives in `~/.local/state/omarchy/container/`
(`instances.json`, `records.jsonl`, `ui-state.json`); records
mirror into imbuuid-mem when it is installed.

QML rendering is verified on the device, not on the build VM —
the fleet's standing grade.
