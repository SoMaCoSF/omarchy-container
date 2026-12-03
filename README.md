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
- `keys.json` — the global keymap, declared as data.
- `tests/test_container.py` — the suite (16 tests).

State lives in `~/.local/state/omarchy/container/`
(`instances.json`, `records.jsonl`, `ui-state.json`); records
mirror into imbuuid-mem when it is installed.

QML rendering is verified on the device, not on the build VM —
the fleet's standing grade.
