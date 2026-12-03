<!-- Ghost Catalog: SOM-DOC-11056-v1.0.0 | somacomarchy.container | SoMaCoSF -->

# Container v1 — build record (SOM-DOC-11056)

Founder order 2026-12-02 ~23:08 PT: "lets get the containers
complete now first" — the fleet's top priority. Spec:
CONTAINER-SPEC.md (SOM-DOC-11054, clauses CT1–CT45). Build
order per spec §9: the smallest container that proves the
pattern — header + switcher, conversation and preflight
migrated, the conversation box docked — with OPEN-6 solved
first. Three founder additions landed during the build and
are folded in: the session-recording consequence (~22:09
PT), the capability model pulled from the imbue-panel crate
(~22:15 PT), and the keyboard shortcuts popup (~22:18 PT).

```mermaid
flowchart LR
  subgraph container["somacomarchy.container (this build)"]
    HDR["header: hex · switcher · panel id · session UUID · verbs"]
    LOAD["QML Loader (OPEN-6)"]
    DOOR["artifact door CT29-32"]
    BOX["conversation box CT25"]
    STATE["State view + session read"]
  end
  REG["chat-surface.json registrations<br/>(installed plugins dir)"]
  ADM["bin/container-admit<br/>request → check → mint session UUID"]
  LOG[("records.jsonl — every receipt<br/>carries sessionUuid")]
  MEM["imbuuid-mem (mirror, when installed)"]
  CONV["conversation Content.qml"]
  PRE["preflight Content.qml"]
  ASK["bin/conversation-ask<br/>(the source channel)"]
  REG --> ADM --> LOAD
  LOAD --> CONV
  LOAD --> PRE
  HDR --> ADM
  BOX --> ASK
  ADM --> LOG
  HDR --> LOG
  DOOR --> LOG
  BOX --> LOG
  LOG --> STATE
  LOG -. mirror .-> MEM
```

## OPEN-6 — the loading mechanism, AS BUILT

**The question.** The spec's §3/CT15 has surfaces declare a
content component; §10 OPEN-6 left the loading mechanism
unspecified — how does one plugin's window instantiate
another plugin's QML content, inside the shell's actual
mechanics?

**The evidence** (from the fleet's trees and the shell's
documented plugin mechanics):

1. The shell is Quickshell. The host loads each plugin's
   panel entry point as a QML file from the plugin's own
   directory (shell.qml's panel Loader — recorded in the
   Tessera panel's header from the shell source) and injects
   a `shell` facade property. Panels are plain Items that own
   their own FloatingWindow.
2. QML file semantics: a component loaded from a file
   resolves its relative imports and sibling types against
   its own directory. The whole fleet relies on this — every
   panel derives its bin paths from `Qt.resolvedUrl(".")`
   and instantiates sibling components (Probe.qml) by name.
3. Nothing in the shell's posture sandboxes file access:
   panels exec arbitrary binaries (`Process`,
   `Quickshell.execDetached`) and read/write their own state
   dirs. A `Loader` with an absolute `file://` source is
   inside the environment's existing trust shape.
4. The one hard constraint: a surface's `Panel.qml` owns a
   FloatingWindow and expects host injection — it cannot be
   content. The mechanism therefore requires the dedicated
   content component CT15 already names.

**The mechanism.** A surface declares
`container.content` (a path inside its own plugin tree) in
its registration. The container sets its Loader's source to
`file://<installed plugin dir>/<content>` and, on load,
hands the item a `containerContext` object:
`{surface, panelId, instanceId, sessionUuid, pluginRoot,
capabilities}`. The component — a windowless Item — resolves
its sibling types and its own `Qt.resolvedUrl` paths against
its own directory, so it drives its own bins exactly as its
standalone panel does. Discovery validates the declaration
before any admission: the file must exist, the path must
stay inside the plugin tree, capabilities must come from
the closed set.

**Grade: TRUE CONTENT HOSTING** — the surface's own
component file is instantiated inside the container window;
this is not window docking. Built at the verb and QML level
and exercised at the data level (discovery over the real
fleet trees admits exactly the two migrated surfaces, with
resolved content paths). **QML rendering is UNVERIFIED** —
no shell runs on this VM; the OMEN is the acceptance
authority, as with every panel in the fleet. Residual risks,
named: (a) if the host's QML engine restricts cross-plugin
file loading (no evidence of any such policy in the fleet's
records; the fleet's own Process/exec posture argues
against a sandbox), the Loader reports Error and the
container states it in the content area with the component
path — the failure is a line, never a blank; (b) a content
component that reaches for the host-injected `shell` facade
gets null — the context contract forbids it; content uses
its own bins only.

**Fallback (not built):** if the device refuses the Loader
route, the spec's allowed fallback is window docking —
surfaces summoned by their standardized doors (CT21) and
docked by window rules. The container's Detach verb already
exercises the door half of that shape.

## What was built

`somacomarchy.container` v0.1.0, tree
`~/workspace/omarchy-plugin/container-panel/`, repo
SoMaCoSF/omarchy-container.

- **Admission** (`bin/container-admit`, CT13–CT14): request
  → registration check → ceiling check (a request outside
  the surface's declared set is refused BY NAME and
  receipted, never clamped — the crate's attenuation rule,
  see the reconciliation) → session UUID minted GYST-shaped
  under the CLI's discipline (SOM-DOC-11051: fnv1a12 fold of
  `lane:container`, type 0x400, prov 0x2, sha256-low42 tail
  over a canon with a per-mint nonce; PROVISIONAL, the K1
  gate on its face, OPEN-3) → instance persisted in
  `instances.json`. Duplicate is a second admission with
  `duplicateOf` lineage (CT12). Close marks the instance
  closed; the display falls to the most recent open
  instance. The container reopens as it was left (CT6):
  instances and the displayed one persist across restarts.
- **Discovery** (`bin/container-probe`): scans the installed
  plugins dir for registrations; admissible surfaces carry
  resolved content paths; every other plugin is listed with
  its reason (no registration / no container section /
  missing component / unknown capability) — stated, never
  an error (CT3). A plugin without a container section is
  absent from the switcher by design.
- **The header** (Panel.qml): hex mark (gold only while an
  instance is displayed — live/selected), the switcher
  (open instances, then "+ name" admit entries), the
  displayed instance's panel id + full session UUID
  (selectable), and the verbs Capture / Detach / Duplicate /
  Close, each enabled only when the displayed instance's
  granted capabilities include it. Capture delegates to the
  conversation surface's Omasnap route via
  `bin/container-capture` (grim fullscreen fallback; a
  named refusal when neither exists) and records under the
  displayed instance (CT8). Detach summons the surface's
  own panel by its door and receipts it; the instance stays
  admitted (CT9's v1 shape — see OPEN items). All rendered
  text is read-only TextEdit + selectByMouse (CT7) — no
  plain Text carries content anywhere in the chrome.
- **The conversation box** (CT25): docked under the
  content, bound to the displayed instance (its line names
  the panel id and session). It sends through the
  conversation surface's own ask path only
  (`bin/conversation-ask` in that surface's tree, found via
  the probe), addressing the displayed surface through the
  decision seam's explicit-address rule (`<surface>: <text>`)
  when the displayed surface is not conversation itself.
  Replies stream (SplitParser, the fleet idiom). Each ask
  receipts under the displayed session UUID.
- **The artifact door** (CT29–CT32, `bin/container-artifacts`):
  a surface exposes exactly what its registration declares
  (label, location, pattern, stateKey); the container lists,
  opens (text only, capped; binary refused by name) and
  exports (to the exportDir setting) — and invents no
  access. Re-running or mutating stays the surface's own
  verb in its own content (CT31).
- **The State view**: the container's own truth in ST form —
  identity + the update contract (Check/Update against this
  repo, clone-authoritative per SOM-DOC-11016 as amended),
  the instance list with full session UUIDs, the
  not-admitted list with reasons, admission refusals, the
  recent record log, the session lookup (below), settings
  as panel controls (capture kind, capture folder, export
  folder — persisted by `bin/container-state`), and the
  Docs seat (README + this record).
- **Self-registration**: the container ships no
  chat-surface.json — it is the host, not a surface, and its
  discovery skips its own tree by name.

## The session-recording consequence (founder, ~22:09 PT)

"Because of this — we have the ability to record panel
activity sessions." Folded in as a named capability:

- Every record the container writes — admissions, refusals,
  switches, captures, detaches, update invocations, asks,
  artifact opens and exports, closes — carries its session
  UUID as a top-level pullable field (`sessionUuid`) in the
  container's append-only log (`records.jsonl`), and the
  same value rides the imbuuid-mem mirror's body
  (`body.sessionUuid`) when the mem plugin is installed.
  Acts that change instance state write through
  container-admit / container-state only, so the instance
  store and the log cannot disagree.
- `bin/container-state session <session-uuid>` prints the
  session's ordered timeline (by seq) derived from the
  records alone. It is also seated in the State view.
- **Boundary, stated plainly:** the timeline covers
  receipted acts through verbs. It is not a screen
  recording, and it captures nothing no verb touched — a
  surface's internal acts receipt only when the surface
  calls the container's receipt path or its act crosses a
  container verb.

## The shortcuts popup (founder, ~22:18 PT)

The header carries a **Keys** button (and Ctrl+/) opening
the shortcuts popup at all times. Two scopes, rendered from
data: the **global** map (the container's own declaration,
`keys.json` in this tree: switch next/prev, admit, capture,
detach, duplicate, close instance, shortcuts, focus box,
close) and the **displayed instance's panel map** (its
registration's `container.keys`: entries of key / action /
gloss). Switching instances swaps the popup's panel section.
A panel with no declaration gets the global map alone, with
the line "This panel declares no keys of its own" printed
in the popup — never an error. The popup's text is
selectable (CT7). The window implements the global chords
while it holds focus (window-scoped `Shortcut`s mirroring
keys.json); a Hyprland-level bind remains the operator's
(CT23).

**Format reconciliation.** The spec addendum from the
keybindings worker had NOT landed in CONTAINER-SPEC.md when
the popup was built, so the popup and loader were built
against the shape in the founder's instruction
(`container.keys`: key / action / gloss). If the addendum's
format differs when it lands, the loader reads only these
three fields per entry and the global file only its `keys`
list — the reconciliation is a field mapping in
containerlib + keys.json, not a redesign. Named here so the
reconciliation is owed, not forgotten. (It landed as
exactly that mapping in v0.1.1 — "The 11058 reconciliation"
below.)

## The 11058 reconciliation (v0.1.1, 2026-12-02)

The keybindings addendum (SOM-DOC-11058, CONTAINER-SPEC
§10, KB1–KB10) landed after v0.1.0 was built, and the
reconciliation owed above is now discharged:

- **Global map: the 11058 map wins.** `keys.json` is now
  the shipped copy of `keybindings/global.json`, verbatim
  in its entries, reserved list and stamp (the file's note
  carries the provenance). Thirteen entries, actions in the
  `container.*` namespace, every entry at global scope.
  Deltas from the v0.1.0 map (10 entries), each named:
  - `Ctrl+Tab` / `Ctrl+Shift+Tab`: REASSIGNED — instance
    switching moved to `Ctrl+Alt+Right` / `Ctrl+Alt+Left`;
    the Tab chords are now container-delivered tab cycling
    inside the displayed surface (container.nextTab /
    prevTab), forwarded to the content component's
    `cycleTab` hook when it offers one (neither migrated
    component does yet — the chord is inert there, stated
    below).
  - `Ctrl+N` (admit): DROPPED. The 11058 map has no admit
    chord; admission stays pointer-driven from the
    switcher.
  - `Ctrl+Shift+C` capture → `Ctrl+Alt+C`;
    `Ctrl+Shift+D` detach → `Ctrl+Alt+D`;
    `Ctrl+Shift+N` duplicate → `Ctrl+Alt+Shift+D`;
    `Ctrl+Shift+W` close instance → `Ctrl+Alt+W` (the
    Ctrl+Alt family, KB5).
  - `Ctrl+/` (shortcuts): kept; action renamed
    container.shortcuts.
  - `Ctrl+L` (focus box) → `Ctrl+Alt+Return`
    (container.focusConversation).
  - `Esc` (close container): CHANGED MEANING — Escape is
    now container.dismiss (popup dismiss; otherwise focus
    release back to the header). It no longer closes the
    container window; the window's Escape handler was
    changed to match the map it teaches.
  - NEW: `Ctrl+Alt+1-9` (showInstanceByIndex — nine
    window Shortcuts over the open-instance positions) and
    `F6` (cycleFocus across header / content / box).
  The window's Shortcut set was rebuilt to mirror the new
  map exactly; the popup and the chords remain the same map
  in two renderings.
- **Loader: the full KB2 shape.** `containerlib.
  keymap_report` reads a registration's `container.keys`
  into (rows, problems): rows carry {key, action, gloss,
  scope} plus the optional `context` and `shadows` (and any
  further declared fields, which ride along unread); the
  probe serves rows as the surface's `keys` and the
  findings as `keysProblems`. The popup renders `context`
  as a "holds: …" qualifier under the gloss and `shadows`
  as the KB6 note ("shadows <action> (KB6)") on the row,
  in both scopes. Admissibility no longer rejects a surface
  over an entry's shape: `container.keys` must be a list;
  everything below that is the report's business.
- **Stated, not fatal — and the KB9 divergence, named.**
  KB9 puts the collision audit at admission as a refusal
  with the chord named. This loader runs the same audit
  (reserved list KB4, the Ctrl+Alt family KB5, collisions
  with the global map, KB6's shadow legs, KB8 duplicates)
  but states its findings in the popup's panel section
  instead of refusing the surface: a malformed entry (a
  core field missing) is dropped from the rows and named
  in the problems; a colliding or unlawfully shadowing
  entry renders as a row AND is named in the problems (the
  global chord wins while contained). The divergence is
  deliberate — the reconciliation brief's discipline: a
  declaration defect is something the operator reads, not
  a surface that vanishes — and it is the founder's to
  overrule; if refused-at-admission is wanted back, the
  audit already computes exactly the findings a refusal
  would name. One consequence of the current global map,
  recorded for the same ruling: every global chord is on
  the KB4 reserved list, so no lawful KB6 shadow exists
  against it — any `shadows` declaration today is inert
  and is stated as such.
- **Registrations wired.** Conversation 0.4.3 and
  preflight 0.2.4 carry their 11058 maps verbatim in
  `container.keys` (8 and 13 entries; their BUILD.md
  sections carry the per-surface deltas — preflight's
  dropped Esc declaration among them). The container probe
  over the real trees serves both maps with zero problems,
  and the 11058 validator still passes (0 collisions, 0
  shadows exercised across the authored maps).
- **Tests.** Suite 17/17: the baseline 16 kept (the probe
  key test now pins the 11058 global map — 13 entries,
  namespaced actions, global scope; the manifest test pins
  the stamp in keys.json), plus a new loader test over a
  fixture declaring the full shape — a context entry rides
  verbatim, a reserved-family chord and an unlawful shadow
  and a keyless entry are each stated as problems, and the
  surface is admitted and instanced regardless.
- **Remainders.** Ctrl+Tab forwarding needs a `cycleTab`
  hook neither Content.qml offers yet (their tab machinery
  lives in the standalone panels in v1); F6's content stop
  focuses the loaded item only if it accepts focus.
  Adoption of the remaining surfaces' 11058 maps rides
  their next versions, as KB10 says. QML rendering of the
  changed popup and chords is UNVERIFIED until the box.

## Migrations (by addition only; standalone panels unchanged)

- **Conversation → 0.4.2** (SOM-DOC-11056 section in its
  BUILD.md): `container` section in chat-surface.json
  (content `Content.qml`; capabilities capture, detach,
  duplicate, artifacts, chat; artifacts verdicts.jsonl +
  captures; keys: Enter = ask) + new `Content.qml` (context
  boxes from its own Probe/verbs; the chat is the docked
  box, not a re-implementation). Suite 85/85 on migrated
  bytes and again from a fresh clone. Landed:
  SoMaCoSF/omarchy-conversation @ 9262d26, cleanup
  5e61cbb (head).
- **Preflight → 0.2.3**: new chat-surface.json registering
  it as a chat surface with adapter `bin/preflight-context`
  (new; emits one `panel-state` block — last run verdict +
  tallies — in the conversation-context shape) + container
  section (capabilities detach, duplicate, artifacts;
  artifacts runs/last-run/verdicts; keys Ctrl+R run —
  implemented by the contained component — and Esc close)
  + new `Content.qml` (standing, floated remedies, Run
  through bin/preflight-run). Suite 30/30. Landed:
  SoMaCoSF/omarchy-preflight @ 54e8bd5.

## Tests

- Container suite: **16/16** (`tests/test_container.py`) —
  discovery (admissible set exact; plain/overreach/broken
  stated by reason), admission (GYST-shaped session UUIDs,
  distinct across admissions, persistence), refusals
  (unknown surface by name; uncontained surface; ceiling
  over-request refused-not-clamped with no instance
  created), duplicate as second admission, close fallback,
  **the session timeline (mixed receipts under one session
  return in seq order as [admit, capture, ask, close];
  the other session's detach does not appear; every record
  carries the pullable sessionUuid; the mem mirror saw the
  same UUID)**, unknown-session read (empty, not an error),
  settings roundtrip + unknown key refused, the artifact
  door (list/read/export), the update check degrading to a
  typed state, manifest/entry points, QML delimiter balance
  on all four QML files.
- Migrations keep their full prior suites green:
  conversation 85/85 (21+44+20), preflight 30/30.
- Integration: container-probe over the real fleet trees
  admits exactly conversation + preflight with resolved
  content paths, capabilities and keys.
- Suite from a fresh clone of the shipped repo: recorded in
  the landing section below.

## The crate reconciliation (founder, ~22:15 PT)

The container's capability model was pulled from the
**imbue-panel crate** (`~/workspace/imbue/crates/imbue-panel`,
SOM-DOC-10420's subject) — the normative source for what a
panel host provides — and reconciled against the spec's set.
The spec remained the build brief; nothing was silently
widened or narrowed. The crate's actual table:

**Sealed host capabilities** (`services.rs`, `pub mod cap`;
manifest names resolve via `cap::bit`, an unknown name is a
manifest parse error — `ManifestError::UnknownCapability`):

| bit | name | crate callable |
|---|---|---|
| 1<<0 | `log` | `ModuleServices::log_event` |
| 1<<1 | `repaint` | `ModuleServices::request_repaint` |
| 1<<2 | `receipt_append` | `ModuleServices::receipt_append` |
| 1<<3 | `mailbox_read` | `ModuleServices::mailbox_read` |
| 1<<4 | `mailbox_append` | `ModuleServices::mailbox_append` |
| 1<<5 | `theme` | `ThemeFfi`, handed at `init` |

**Module→host requests** (`requests.rs`, `HostRequest`, stable
u32 kinds): 1 `open_panel`, 2 `close_self`, 3 `focus_panel`,
4 `spawn_load`, 5 `close_load`, 6 `append_receipt`,
7 `mailbox_append`, 8 `request_repaint`, 9 `custom`. Unknown
kinds decode to `Custom{"unknown:<n>"}` — logged, never
silently dropped.

**The rest of the model:** the manifest (`manifest.rs`:
panel_uuid, name, version, epoch, forked_from
{parent_uuid, parent_hash}, the ABI triple pin fields,
license, provenance, min_host_build, capabilities, chords,
revocation_epoch); admission (`admission.rs`: an 8-step
pipeline — signature presence + Ed25519 verify, manifest
parse + identity binding, triple-pin handshake, attenuation
proof, fork lineage, epoch floor, revocation, PDP — every
refusal a `Blocked` receipt naming the gate); receipts
(`receipts.rs`: Dispatch / Completion / Blocked, hash-chained,
`verify_chain`); the loader (`loader.rs`: discovery, kill
switches — a global env switch and a per-panel `.disabled`
file — and an *announced* static fallback; modules are never
unloaded in v1; UPDATE = download + restart); the vtable
(`vtable.rs`: init / frame / on_command / save_state /
restore_state / run_self_tests / shutdown — state is an
opaque blob the host stores at
`~/.imbue/panels/<panel_uuid>/state.json`; "the module never
receives file paths"). The pilot (imbue-panel-whatsnew)
requests LOG | REPAINT | THEME.

**Reconciliation — each container capability against the
crate:**

| Container capability (CT13 set) | Crate source | Container expression | Divergence |
|---|---|---|---|
| `capture` | none; nearest shape is `HostRequest::Custom` (kind 9) | bin/container-capture via the Omasnap route, recorded under the displayed session | **Container-only (gap G-1).** The egui host offers no capture service; the shell environment has one (Omasnap). Reason: shell capability with no crate counterpart. |
| `detach` | `HostRequest::OpenPanel` (kind 1) | the surface's own panel summoned by its door; instance stays admitted | Target differs: the crate opens *another* panel by name; detach re-opens *the displayed instance itself* as a standalone panel. Reason: QML panels are host-loaded windows — the container cannot reparent one; the door summon is the shell's only equivalent. |
| `duplicate` | `HostRequest::SpawnLoad` (kind 4); lineage: manifest `forked_from` | a second admission, new session UUID, `duplicateOf` named | Object differs: the crate spawns a *load* (an imbue-loads citizen), the container duplicates a *panel instance*. Lineage is by id reference only — no parent hash (the crate binds parent_uuid + parent_hash). Reason: the shell has no load citizen; admission is the container's instancing act. Closing the hash gap rides the record log's own chaining — not built (gap G-2). |
| `artifacts` | none as a capability; nearest mechanisms are `save_state`/`restore_state` (opaque blobs) and `mailbox_read` | the artifact door: declared files listed / opened / exported by path | **The sharpest divergence in this build, named at full size:** the crate's rule is "the module never receives file paths"; the container's door is path-based. Reason: shell constraint, not intent — QML panels already live on files (their bins read and write their state dirs; there is no opaque-blob state service in the shell for the container to broker). The door is bounded by the surface's own declaration, but it is not the crate's seal. Founder ruling invited (gap G-3). |
| `chat` | `mailbox_read` / `mailbox_append` (bits 3/4), `HostRequest::MailboxAppend` (kind 7) | the docked box over the conversation surface's ask path (the source channel) | Shape differs: the crate's channel is record append/read on the identity mailbox; the container's talk path is a request/response ask against the local serve. The rhyme is real — the panel talks through a host-owned channel, never its own connection — and chat receipts do land in the mem store, but the ask itself has no crate equivalent. Reason: the fleet's channel is the Tessera serve. |
| (the receipt discipline — not a CT13 capability, but the container's spine) | `receipt_append` (bit 2), `HostRequest::AppendReceipt` (kind 6), `receipts.rs` | every container/instance act receipts through the container's verbs into records.jsonl + the mem mirror; surfaces never keep a private ledger for container acts | **Full match in shape** — the crate's strongest rhyme with this build. One divergence: the crate's ledger is hash-chained with `verify_chain`; the container's log is seq-ordered and append-only but NOT hash-chained in v1 (gap G-2, shared with duplicate). |
| (admission itself) | `admission.rs` 8 steps; attenuation: `requested & !profile != 0` → "over-request refused (not clamped)" | registration check + declared-set ceiling, over-request refused and receipted | The attenuation rule matches exactly, including never-clamp. The other steps diverge: no signature verification (shell plugins are unsigned trees; trust = the repo + the update contract's byte grading), no epoch floor or revocation (version standing rides SOM-DOC-11016), no PDP (the human at the switcher is v1's policy point). Gaps G-4/G-5. |

**Crate capabilities the spec did not carry** (named gaps
for the founder's ruling — not silently dropped):

- **G-6 `log` (bit 0):** the crate seals a log call; the
  container offers none — QML panels log through the shell.
  No container expression in v1.
- **G-7 `repaint` (bit 1) / `request_repaint` (kind 8):**
  no container expression; QML's declarative binding makes
  an explicit repaint verb meaningless. The probe refresh
  cycle is the nearest analog.
- **G-8 `theme` (bit 5):** the crate seals theme behind a
  capability and hands a snapshot at init; the shell gives
  every QML panel ambient access to the theme singletons
  (qs.Commons Color/Style). Divergence by environment: the
  container cannot seal what the shell hands out ambiently.
- **G-9 `close_load` (kind 5):** pairs with spawn_load; no
  container expression (Close closes instances, not loads).
- **G-10 kill switches + static fallback (`loader.rs`):**
  the crate can force a panel static (global switch,
  per-panel `.disabled`) with the fallback *announced*. The
  container has no kill switch; a content component that
  fails to load is stated in the content area with its path
  — an announced failure, but a weaker one. A
  `<surface>.disabled` convention for the switcher is a
  small future addition if the founder wants it.
- **G-11 `run_self_tests` (vtable):** crate modules carry
  host-runnable self-tests. No container verb runs a
  surface's suite in v1 — preflight IS the fleet's
  self-test surface and is not wired to the container as
  one. Named, not built.
- **G-12 manifest fields:** the crate's manifest carries
  epoch, forked_from, provenance, min_host_build, chords
  and revocation_epoch; the fleet's plugin manifests carry
  none of these, and chat-surface.json declares no chords
  field (the shortcuts popup's `keys` are the container's
  own addition, § above). Version standing rides the
  update contract instead.

**Spec-side, no crate source** (the other direction):
session UUID issuance (the crate's identity is a static
per-panel `panel_uuid` in its manifest; the container mints
per-instance session identity on top — the founder's session
law of 2026-12-02, which postdates the crate); CT7 text
selectability (a renderer law; no crate counterpart);
station binding (CT9/SOM-DOC-10956 — a shell-only concept);
the update button (CT44 — and here the crate actually
rhymes: its loader's rule is "UPDATE = download + restart",
the same posture as SOM-DOC-11016's apply + shell restart).

## What v1 does NOT do — OPEN items carried

- **Mission Control (CT33–CT36): NOT built.** It is a
  read-only view surface in the spec; it did not fall out
  of this build and was not gold-plated into it. The
  container's State view carries the fleet truth v1 needs
  (instances, refusals, records); the Mission Control
  surface — manager verbs + the domains registry as its
  DB, deploy verbiage as its status language — is the
  named next surface, admitted like any other when built.
- **OPEN-1** (the general panel-kind summon verb): Detach
  uses the per-panel door (`omarchy-shell <panelId> open`,
  the conversation precedent). The general verb remains
  TO-VERIFY per SOM-DOC-11008 §9.
- **OPEN-2** (detach of a non-displayed instance): Detach
  acts on the displayed instance only in v1; the Station
  push is active-window only, as the spec records.
- **OPEN-3** (session-UUID mint authority): all session
  UUIDs are PROVISIONAL under the K1 gate, stated on the
  face of the mint in containerlib.
- **OPEN-4** (text/artifact rules inside web content): the
  RYD dashboard's web content is out of v1, as specced.
- **OPEN-5** (Mission Control actions): moot until the
  surface exists; reads-only posture carries.
- **OPEN-6**: SOLVED as built (above) — true content
  hosting by Loader, device verification owed.
- The shortcuts addendum reconciliation: DISCHARGED in
  v0.1.1 (the section above) — with one deliberate
  divergence from KB9 (stated problems in place of
  admission refusals) left as the founder's ruling to make.
- Gaps G-1…G-12 (above) are the founder's rulings to make;
  none was silently widened or narrowed in this build.
- QML rendering of every QML file in this build (container
  + both Content.qml components) is UNVERIFIED until the
  box.

## Landing

- Container: SoMaCoSF/omarchy-container (public, created
  under the founder's order) — v0.1.0 landed @
  `643e0483c68666e1cd8aba673dbb8c55286e5fe3` (git ls-remote
  == local HEAD); suite 16/16 run from the tree and again
  from a fresh clone of the pushed copy.
- Conversation 0.4.2: SoMaCoSF/omarchy-conversation @
  9262d26, cleanup head `5e61cbb1a526c5e1f55df0ac52d17dc05344d2d3`;
  suite 85/85 from the tree and from the landing clone; the
  local dist zip was rebuilt (28 files, 120,048 B).
- Preflight 0.2.3: SoMaCoSF/omarchy-preflight @
  `54e8bd599a09160ed302864ead83a46910703c5d`; suite 30/30.
- The fleet index (SoMaCoSF/somacomarchy-plugins) gained
  the container row and the two version moves in the same
  act.
- **v0.1.1 (the 11058 reconciliation):** container landed @
  `605eeef0a688ddb8c92c3a59deb45082ac4f912d` — suite 17/17
  from the tree and again from a fresh clone of the pushed
  copy. Conversation 0.4.3 landed:
  SoMaCoSF/omarchy-conversation @
  `8b059a08791055b68981e3e2c42fcfc78e51f28c` — suite 85/85
  from the tree and from a fresh clone (the clone must sit
  beside the imbuuid-mem tree: the suite resolves that
  sibling by relative path, and a clone dropped in /tmp
  fails on the missing sibling, not on the code). Preflight
  0.2.4 landed: SoMaCoSF/omarchy-preflight @
  `0096e0ce284167d8652f2a5239c9df7b961cecfd` — suite 30/30
  from the tree and from a fresh clone. The fleet index
  moved all three rows in the same act:
  SoMaCoSF/somacomarchy-plugins @
  `62c5f2c7aa4f2c052a86b4396e73017c6167d520`.

## v0.2.0 — God's View (founder direction from device use, 2026-12-02 ~23:39 PT)

The founder ran v0.1.x on OMEN-02: admission, the header and
the conversation box work, but the switcher was fleet-blind —
the State view listed every other plugin as "no
chat-surface.json — not a registered surface," INCLUDING
somacomarchy.conversation, which ships a registration. His
words: "the dropdown should for me while we dev show all the
panels — need an admin view, god's view — and greyed panels
if selected, it will install it." And, pointing at the
settings block sitting inside State: "why is this here."

### The diagnosis (first, before any fix)

**Discovery is correct; the box's installed conversation is
stale.** Evidence, all reproduced this run:

1. Discovery over an installed-layout fixture built from the
   REAL published trees (fresh clones of
   SoMaCoSF/omarchy-conversation @ 0.4.3 and
   omarchy-preflight @ 0.2.4, laid out as
   `plugins/somacomarchy.<name>/`) admits BOTH surfaces with
   resolved content paths. The regression test
   (`test_discovery_regression_real_trees`) copies the real
   trees' manifest + registration + content component into
   the fixture layout and asserts exactly that; it runs, it
   does not skip, in this workspace.
2. The registration entered conversation's repo in **v0.4.0**
   (commit 5145486, "chat-surface registration"); the
   container section followed in v0.4.2. The v0.3.0 tree
   (a6cb12b) contains NO chat-surface.json at all. An
   installed copy older than v0.4.0 therefore produces
   exactly the box's line — "no chat-surface.json — not a
   registered surface" — because in that copy the file
   genuinely does not exist. The box's conversation was
   device-proven in its pre-0.4.x form and its 0.4.x update
   was still an unreported box-side step when the container
   first ran.
3. The remaining rows on the box were accurate as far as
   they went: forma, imbuuid-mem, manager, tessera, cli and
   removeyourdata ship no chat-surface.json even today, and
   infomarchy / station are third-party. What was missing
   was not accuracy but the DISTINCTION — a stale copy of a
   panel whose repo HAS a registration reads identically to
   a panel that has none anywhere. God's View exists to
   make that distinction visible and actionable.

No discovery fix was invented: the scan, filename and
section rules are unchanged. What changed is what the
container KNOWS around the scan (the index) and what a
greyed row can DO (below).

### What was built

- **The merged fleet view** (`containerlib.fleet_view`,
  served by the probe as `fleet`, readable standalone via
  `bin/container-fleet`): the shipped fleet index
  (`fleet.json` at the tree root — a snapshot copy of the
  super repo's index, the same shape and discipline the
  somacomarchy CLI ships, refreshed per release) graded
  against the local plugins-dir scan. States: **host** (the
  container itself), **admitted** (registered, open
  instance), **registered** (container-ready, no open
  instance), **installed-unregistered** (greyed; the
  discovery reason named — a stale copy and a
  never-registered panel now read differently, because the
  act below can tell them apart), **not-installed**
  (greyed), **package-route** (seat/theme: named, never a
  plugin-add offer — the CLI's route rule, install line
  prefix, verbatim). Installed dirs the index does not
  carry (infomarchy, station, any unindexed member) are
  appended with their discovery reason and a thirdParty
  flag where the id is not the fleet's.
- **The God's View switcher**: the header dropdown is the
  fleet, whole — instances, admit entries, then the greyed
  rows in index order, greyed in the delegate (dimmed
  selectable text, CT7 holds) with the state in the label.
- **Select-to-act** (`bin/container-fleet act <panelId>`):
  the selection IS the founder's tap; nothing runs
  automatically. A not-installed row launches
  `omarchy plugin add <repo> --enable` terminal-mediated
  (the fleet's install-class pattern, tessera-deps'
  xdg-terminal-exec shape) and receipts `fleet-install`.
  An installed-unregistered row fetches the PUBLISHED
  repo's chat-surface.json at act time only (the probe
  stays local): if the published repo carries a container
  section the installed copy predates, the row runs that
  plugin's own update verb (bin/<name>-update, never the
  -check half) terminal-mediated and receipts
  `fleet-update`; if it carries none, the act returns
  `cannot-host` — "the published repo carries no container
  registration — this panel cannot be hosted yet" — and
  offers nothing. Package-route rows offer nothing with
  the route named; third-party rows with no tracked repo
  offer nothing with that stated. After an act, the panel
  re-probes; the switcher re-scans.
- **State view reorganization**: container settings
  (capture kind, capture folder, export folder) moved OUT
  of State into their own **Settings** seat; Docs into
  their own **Docs** seat (both were nested in State in
  v1 — the founder's "why is this here"). State keeps
  identity + the update contract, instances, the fleet
  states with reasons and both versions, admission
  refusals, recent records, and the session timeline
  lookup. Settings persistence is unchanged (the same
  container-state verb path, roundtrip-tested; a structure
  test pins the seats in Panel.qml).

### Tests

Container suite **22/22** (17 prior + 5 new): the
real-tree discovery regression (runs, not skipped, against
the workspace's real conversation/preflight trees); the
fleet view rendering all states from fixtures (host /
registered / admitted-after-admission /
installed-unregistered with the stale-copy reason /
not-installed / package-route / third-party
installed-unregistered); select-to-install issuing the
exact plugin-add command for a missing entry through the
stub runner and none for a package entry or a repo-less
third-party row, with the fleet-install receipt written;
the update offer (published registration fixture +
installed update verb → the verb is launched) and the
cannot-host refusal (no published registration → offered:
false, no command); the settings seat structure. The
surfaces' suites: conversation **85/85** green (44+21+20);
preflight's shipped 0.2.4 suite shows **one pre-existing,
environment-sensitive failure** (`test_parity_with_skill_
checker`: Tessera grades PASS vs UNKNOWN between its two
checkers — a live-state parity read, unrelated to this
build; preflight's working tree also carries another
lane's uncommitted work, untouched here). QML delimiter
balance stays green on all four QML files.

### Landing

- Container v0.2.0: SoMaCoSF/omarchy-container — the
  God's View commit `3610d9061c7c73083e44c016afbde5a138c6eea0`
  plus the shipped-fleet.json refresh and this record
  (git ls-remote == local HEAD); suite 22/22 from the tree
  and again from a fresh clone of the pushed copy (the
  real-tree regression skips in a bare clone — it needs
  the workspace's sibling trees, and runs green there).
- The fleet index (SoMaCoSF/somacomarchy-plugins) moved
  the container row to 0.2.0 in the same act @
  `dc3cd0b4df2f40aa700e517b2d7366e45a471ec8`.

### Remainders

- QML rendering of the God's View dropdown (the custom
  greyed delegate especially) is UNVERIFIED until the box,
  as ever. If the shell's ComboBox rejects the delegate
  shape, the labels still carry the state in text — the
  grey is emphasis, not the only signal.
- The published-registration check happens at act time and
  reads the repo's HEAD chat-surface.json over the
  network; RYD's registration, when it lands, must land on
  the branch the box tracks — the check reads the default
  branch, and RYD's imbued build lives on
  imbuement-first-class (named here so the row's verdict
  is read correctly until then).
- The shipped fleet.json is a per-release snapshot: a
  plugin published between container releases is absent
  from the God's View index rows until the next container
  release refreshes the copy (it still appears as an
  installed-unregistered row once on the box). The CLI's
  data has the same property; the refresh discipline is
  the release, as with the CLI.

## v0.3.0 — the Widget Language (SOM-DOC-11054 §11, 2026-12-02)

Founder ruling ~23:13 PT: "we already speak QML to
tessera — so direct tessera QML widget seems
appropriate." The harvests found the prize is the
CONTRACT — one declared unit, an injected context object,
the host renders (jankeesvw's omarchy-notification-center
and kosmosoid's omarchy-desktop-widgets, both MIT,
SOM-DOC-11059) — and this container already IS a QML host
whose `containerContext` is that object. No foreign host,
no new dependency: the widget language is native here,
contract credited to its origins above and in the spec's
§11 addendum, which this build implements (clauses
W1–W9).

```mermaid
flowchart LR
  DECL["declarations: a surface's container.widgets + the host's widgets.json"] --> PROBE["container-probe: resolve_widgets against fleet rows / instances / records / state dirs / verb bins"]
  PROBE --> STRIP["Panel.qml header strip: fleet widgets, then the displayed surface's — value + gloss, grade on the face, series as sparkline"]
```

**The declaration shape, as built.** An entry is
`{id, type, source, gloss}`: id a slug unique in its set,
type one of the closed four (`count`, `state`, `tally`,
`series`), source a string in the W4 grammar, gloss the
chip's caption. A surface declares in the `widgets`
array of its registration's `container` section; the
fleet widgets declare in this tree's own `widgets.json`
(the keys.json precedent — the host eats its own
cooking). Admissibility requires `container.widgets` to
be a list when present; entry-level problems are stated
by the probe (`widgetsProblems`), never refusals — the
keys discipline.

**The source grammar, as built** (`_parse_source` in
containerlib): `fleet:<field>` (closed field set; v0.3.0
ships `updatesPending` — installed rows whose readable
version tuple is behind the index's, counted from the
same rows the fleet view renders), `instances:<surface>`
(the instance store), `state:<stateKey>/<file>.json:
<path>` (the artifact door's base rule — CONTAINER_STATE_
HOME, else the state home — with the dotted path walked
key by key), `verb:<panelId>/<bin>:<path>` (the named
plugin's tree bin run for its single JSON object), and
`records:<field>[=<value>]@<window>` (the record log,
series only). Resolution runs entirely through paths the
container already has; a verb source is the only one that
executes anything, and it runs a shipped bin of an
installed plugin, the same trust the fleet's probes
already run under.

**The reading rule.** Every resolution yields
`{id, type, gloss, source, grade, text}` — grade `ok`,
`stale` (a state document whose `checkedAt`/`ts` is older
than 24h), `absent` (source or named value not on this
box), `unknown` (unreadable). A non-ok grade renders its
state word — "not recorded", "none recorded", "unknown"
— never a fabricated number. `count` renders a number,
or a list/dict's length; `state` renders its face (a list
reads as its last entry — a stream states where it
stands; a dict reads as its summary/state/verdict/status
field, else "name → outcome") plus a `short` (the face
before the first " — ", so "NOT READY — …" chips as
"NOT READY"); `tally` resolves each leg of its
comma-list source independently and renders "N/M up"
with absent legs named; `series` buckets the record
log's matches (at most 48 buckets, window `<n>h`/`<n>d`,
24h default) and shows the window total beside the
sparkline.

**The first widgets (W9).** Fleet, in `widgets.json`:
`updates` (count, `fleet:updatesPending`, "updates
pending"), `last-heal` (state,
`state:preflight/last-run.json:heals`, "last heal" — the
absence is the reading until a heal records; preflight
v0.4.0's heal lane is what will write it), `services`
(tally over the tessera and RYD serve probes'
`server.up`, "services up"), `activity` (series,
`records:sessionUuid@24h`, "session acts · 24h").
Conversation v0.4.4 declares `sessions` (count,
`instances:conversation`); preflight v0.3.1 declares
`verdict` (state, its last-run `verdict`). The probe
emits the fleet readings at `widgets.fleet` (plus
`widgets.problems`) and each surface's at
`surfaces[].widgets` / `widgetsProblems`.

**The strip.** Panel.qml's header, right of the
switcher, before the identity line and the container
verbs: a Repeater over the fleet widgets followed by the
displayed surface's. Value bold, gloss caption-sized,
grade carried in the value's color (foreground = ok,
accent = stale, darker = absent/unknown); a series chip
draws its sparkline on a 46×14 Canvas from the reading's
points. CT7: every chip text is a read-only TextEdit with
selectByMouse — the strip's geometry allows it (each chip
is a short row; nothing is clipped), so the gloss is
selectable like all chrome text. Switching instances
swaps the surface section of the strip; the fleet section
never moves.

**The validator (W8).** `widget_source_check` shape-
checks a source: it parses, the closed sets hold, a
state source stays inside its state dir and names a
`.json` file, a verb source's bin exists in the named
plugin's tree. The suite runs it over every source in
the registrations this release ships — this tree's
`widgets.json`, omarchy-conversation's and
preflight-panel's `chat-surface.json` — skip-guarded in a
bare clone like the discovery regression; a dangling
source fails the suite.

**Tests.** The suite grows 22 → 27: the four renderers
against fixture data (fleet fixture + stub serve probes:
updates "4", services "1/2 up" with legs up/down, verdict
short "NOT READY", activity 24 points summing to the face
total), the heal reading and the stale grade, unreadable
sources rendering state words with the surface still
admitted, the shipped-registration validator, and the
strip's structural placement (after the switcher, before
Capture). Conversation's suites stay green (85) and
preflight's stays green (42) with their declarations in.

**Remainders, stated plainly.** QML rendering of the
strip is UNVERIFIED until the box — the suite proves the
probe's readings and the QML's structure, not pixels.
The desk/ambient seat (the harvests' Bottom-layer cards)
is a later layer decision and is NOT in this build —
header strip only, per the brief. The updates count
grades only rows whose installed and index versions both
parse; an unreadable version is never counted pending.
The last-heal widget reads a `heals` list preflight does
not write yet — until the heal lane lands it states
"none recorded", grade absent, which is the honest
reading.

## v0.3.1 — the Fleet seat (founder device report, 2026-12-03 ~00:23 PT)

The founder, on the box with container 0.2.0: "it only
gives me the preflight dropdown — there is no gods view
yet."

### The diagnosis

The 0.2.0 build put the fleet inside the switcher, and the
switcher is the wrong furniture for a board. Its model
(Panel.qml, `switcherTargets`) renders three things: open
instances, "+ name" admit entries for registered surfaces
with no instance, and greyed select-to-act rows for exactly
three states (installed-unregistered, not-installed,
package-route). Rows in the host, admitted, and registered
states never appear as fleet rows at all — the host row is
excluded by design ("not repeated"), an admitted panel
appears only as its instance, a registered one only as a
"+ name" line with no state and no version. Nothing in the
dropdown shows the fleet whole, and the only complete fleet
rendering anywhere in the panel was a plain-text list
inside the State seat (a Repeater of read-only TextEdits:
name, state, versions, reason — no actions). A dropdown
that answers "which instance am I looking at" cannot also
be the board that answers "what is the fleet and what can
I do about each row" — so on the box there was, in fact,
no God's View to find. The data path was never the
problem: `containerlib.fleet_view()` already merged the
shipped index with the local scan into per-row states; it
was rendered in the two places the founder wasn't looking
for a board.

### What was built

- **The Fleet seat.** A third seat beside Content and
  State (seat order: Content, State, Fleet, Settings,
  Docs), rendering `probe.fleet` — the same merged fleet
  view, no second probe — as a board: name, state word,
  installed/index version pair where known, the reason or
  why-not, and the row's act as a real Button. Showing the
  seat re-probes; an act's return re-probes (the shared
  fleetActProcess). The switcher is unchanged: it stays
  the instance switcher. State keeps its text list of the
  same rows, its gloss now pointing at the seat.
- **Per-row actions, single-sourced.** `fleet_action(row)`
  in containerlib derives each row's offer from its state
  — Install (not-installed with a plugin route), Update
  (installed-unregistered with a tracked repo), Admit
  (registered), Open (admitted) — or kind None with the
  why-not in the act's own words (host: the host itself;
  package-route: the route named; no-repo rows: no
  published registration can be checked). The derivation
  mirrors the act's branches, so the board never promises
  what the act would refuse; the one outcome only the act
  can know (a published repo carrying no registration) is
  still the act's to state, in the notice line.
- **`container-fleet act` covers every state.** It already
  handled install / update / package-route; it now also
  admits a registered row (dispatching to the
  container-admit verb, `--via fleet` — admission stays
  single-sourced in its own verb, receipts as usual, plus
  a fleet-admit receipt), opens an admitted row (the
  container-state display verb, plus a fleet-open
  receipt), and states the host row's no-offer instead of
  erroring. Admit/Open outcomes move the panel to the
  Content seat, where the instance is displayed.
- **Seat chords, coordinated with SOM-DOC-11058.** The
  seats take `container.selectSeat` on
  `Ctrl+Alt+Shift+1-5` in declared order — numbered chords
  in the container's own family (KB5), NOT bare `Alt+<n>`:
  KB8(a) gives `Alt+<n>` to the panels' tab seats, and a
  global `Alt+<n>` collides with every panel map in both
  KB9 audits (the authored validator and the runtime
  keymap_report both flag panel-key == global-key). The
  amendment is recorded in CONTAINER-SPEC §10 and in
  KEYBINDINGS.md; keys.json and keybindings/global.json
  both stand at 18 entries, and the validator re-run is
  VALID — 0 collisions, 0 shadows, 72 panel + 18 global.

### Tests

Suite 27 → 29, all green on final bytes (tree; the
fresh-clone run is recorded under Landing). The fleet-view
test now asserts every fixture row's derived action
(install / update / admit / open / none-with-why-not,
including the third-party no-repo row); a new act test
drives the board's dispatch end to end — dry-run admit
changes nothing, act admits a registered row (instance
displayed, admit + fleet-admit records present), act on
the admitted row opens it (fleet-open receipt), act on
the host row offers nothing with the reason named; a new
structural test pins the seat's place in the seat order,
the board's wiring (probe.fleet model, fleetRowAct →
container-fleet act), the chord wiring, and keys.json's
five selectSeat entries in declared order. The two global
-map count assertions moved 13 → 18 with the amendment.

### Landing

v0.3.1, built on v0.3.0 (588fc76 — the widget language
landed first; this release is the next after it). Pushed:
repo head acf5746 (the four v0.3.1 commits over 588fc76);
suite 29/29 on the tree and 29 OK from a fresh clone of
the pushed repo (2 skip-guarded real-tree regressions
skip in a bare clone, as designed). The SOM-DOC-11058
validator re-run on the amended maps: VALID, 0
collisions, 0 shadows, 72 panel + 18 global. The fleet
index row bump in the super repo is WITNESS's act, as
ever.

### Remainders

- QML rendering is UNVERIFIED until the box, as ever: the
  suite proves the data path, the act dispatch, and the
  QML's structure, not pixels. The founder's next box pass
  is the acceptance: the Fleet seat should show the whole
  fleet with a button on every actionable row.
- The State seat still carries its text fleet list under
  the new pointer gloss — kept deliberately (State is the
  container's truth summary); if the founder finds it
  redundant beside the board, removing it is a small
  later act, not this one's call.
- Compositor claims on the new chords are device-owed
  (KB10's standing edge), as with every chord in the map.

## v0.3.2 — the header layout repair + the Fleet landing (founder device report, 2026-12-03 ~00:31 PT)

### The device evidence

The founder's screenshot (OMEN-02, container ≥0.3.0):
the widget strip renders and reads true (6 updates
pending · none recorded, last heal · 2/2 up, services ·
the session-acts sparkline), but the header is broken
on the real shell — the identity line
(somacomarchy.preflight · session 400c4a11-…) wraps one
character per line down the right side of the window,
the seat tabs are nowhere visible, the content area is
empty, and the header row floats mid-window instead of
pinning to the top. His 0.2.0 screenshot had a correct
header. He also reports the bar's panels button "only
loads into preflight in a weird view" — the broken
header over the last-displayed instance, with no God's
View anywhere in reach.

### Root cause (diff evidence)

`git diff 3610d90 588fc76 -- Panel.qml` (v0.2.0 →
v0.3.0): the ONLY change to the header row is the
insertion of the widget strip between the switcher and
the identity line. The v0.3.1 seat wiring touched the
seat row and below, not the header's geometry. The
strip as shipped carried no layout constraints at all:
each chip is a RowLayout of two read-only TextEdits
(value + gloss) with no width or height bounds, so the
strip's implicit width is whatever the box's font
metrics make the unwrapped text.

The identity line was the header's one flexible
element: `Layout.fillWidth: true` with
`wrapMode: TextEdit.Wrap` and no minimum width. In a
RowLayout, when the row's total preferred width exceeds
the available width, the deficit comes out of the
flexible items first — here, entirely out of the
identity. Squeezed toward zero width, Wrap broke the
identity's long unbreakable session string a character
at a time (a word longer than the line wraps at
character granularity), the TextEdit's implicit height
grew to fifty-plus lines, the header row grew with it
to fill the window (its contents vertically centered —
the "floating" header of the screenshot), and the seat
row and the content column were pushed below the
window's bottom edge. The 0.3.0 header comment's claim
that the strip's geometry left "nothing clipped" was
written from the VM, where nothing renders; the box
falsified it. The readings were never wrong — the
geometry was the whole defect.

### The fix (Panel.qml, minimal delta from the working idiom)

- The strip's value TextEdit: `Layout.maximumWidth:
  150`, `Layout.maximumHeight: 26`, `wrapMode:
  TextEdit.NoWrap`, `clip: true`. The gloss TextEdit:
  `Layout.maximumWidth: 170`, `Layout.maximumHeight:
  24`, NoWrap, clip. Chips are sized to content and
  capped; a long reading clips at its cap.
- The identity line: keeps `Layout.fillWidth: true`
  (the header's flexible element, as in the working
  builds) and gains `Layout.minimumWidth: 220`,
  `Layout.maximumHeight: 24`, `wrapMode:
  TextEdit.NoWrap`, `clip: true`. An over-subscribed
  header now degrades to a clipped identity tail (the
  full text stays selectable and copyable) — never to
  a collapsed column, never to a height explosion.
- The header row: `id: headerRow` and
  `Layout.maximumHeight: 64` — its height is fixed by
  its controls, with the cap as the hard backstop.
- The seat row gains `id: seatRow` and stays
  unconditional chrome — it has no `visible` binding
  and never did; it vanished from the screenshot only
  because the header's height pushed it out of the
  window.

### Structural guards

Two tests join the suite (31 total):
`test_header_layout_structure` pins the header row as
the root column's first item and the seat row as its
second, the header row's height cap, the identity
line's fillWidth + minimumWidth + maximumHeight +
NoWrap, the strip chips' width/height caps and NoWrap
(both TextEdits), and the absence of a `visible`
binding on the seat row itself.
`test_open_lands_on_fleet_seat` pins open()'s Fleet
selection and the in-panel acts' Content landing.
Stated plainly: these guards pin STRUCTURE, not
pixels. QML rendering remains box-verified only — the
suite proves the constraints are declared; the OMEN
proves they hold on the real shell.

### The bar entry lands on Fleet

Invocation audit: the bar widget's left click runs
`omarchy-shell shell toggle somacomarchy.container`
(no payload); the Service's IPC `open()` runs
`omarchy-shell shell summon somacomarchy.container
"{}"` (an empty payload); `Panel.open(payloadJson)`
received that payload and ignored it. No invocation
anywhere names a target instance — instance display is
an in-panel act (`container-state display`, the Fleet
board's Open button), never a summon shape. There is
therefore no distinguishing signal for open() to read,
so, per the brief's fallback: **a generic open lands on
the Fleet seat unconditionally** — `open()` now calls
`showSeat("fleet")` before showing the window. An
in-panel fleet admit/open still lands on the
instance's Content seat (fleetActProcess, unchanged),
and the seat buttons/chords move from Fleet as usual.

### Landing

v0.3.2, built on v0.3.1 (c91bfaf). Pushed: repo head
f0970a1 (the two v0.3.2 commits over c91bfaf); suite
31/31 on the tree and 31 OK from a fresh clone of the
pushed repo (2 skip-guarded real-tree regressions skip
in a bare clone, as designed). The fleet index row
bump in the super repo is WITNESS's act, as ever.

### Remainders

- QML rendering is UNVERIFIED until the box, as ever —
  doubled here, because this release is a geometry fix
  for a defect only the box could show. The founder's
  next box pass is the acceptance: the header pinned to
  the top at control height, the seat row visible, the
  Fleet seat as the landing from the bar's panels
  entry.
- The caps (150/170 chip widths, 220 identity floor,
  64 header height) are chosen against the fleet's
  current readings; a future widget whose value is
  legitimately longer will clip at its cap and be
  visible doing so, which is the intended failure mode
  — widen the cap in the declaration's renderer, never
  remove it.

## v0.4.0 — the single-file widget form (founder order, 2026-12-03 ~00:40 PT)

### The order and the contract

Founder: "use the qml single file widget format from
those repos." The format (SOM-DOC-11059, confirmed from
both hosts by SOM-DOC-11060): a widget is ONE QML file
whose root Item carries `title` / `detail` properties
and a `titleClicked()` signal, reading an injected
`center` object it never declares. The two upstream
hosts' centers DIFFER — the notification-center host
adds `carrying` (settable) and `close()` — so the
PORTABLE surface is the common subset, and §11 gained
W10–W14 recording it as the portability contract:

- **W11, exact:** `title` / `detail` / `titleClicked()`
  on the root; `center.opened` / `foreground` /
  `accent` / `fontFamily` / `textFamily` / `openUrl`
  (http(s)-only) — same names, same meanings as both
  upstream hosts. `fontFamily`/`textFamily` are the
  upstream names, served from this shell's own values
  (`Style.font.family`, "Liberation Sans").
- **W12, ours and additive:** `center.surface` (the
  displayed surface's identity), `center.sessionUuid`,
  `center.readings` (the probe's W1–W9 resolutions by
  id, each whole — value and grade together; the
  reading rule binds file widgets through it). The
  center host's `carrying`/`close()` are stubbed
  (never-true / no-op) so center-shaped files load;
  they are neither subset nor ours, and the spec says
  so.
- **W12's stated divergence:** `opened` here means
  this container's window is visible; the desk host's
  literal meaning is an uncovered workspace, the center
  host's an open panel. The discipline is one (poll
  only while seen); the literal is each host's own,
  recorded in the clause.

### As built

- **Declarations:** a `widgets` entry may be
  `{id, file}` (`containerlib.widget_form` /
  `widget_report`): a relative `.qml` path, contained
  by shape (no absolute, no `..`) and by resolution.
  The probe (`file_widget_rows`) resolves it against
  the declaring tree's root — the artifact door's base
  rule; the fleet set resolves against this tree — and
  emits a path row `{id, form, file, path, url, owner,
  missing}` (fleet: `widgets.fleetFiles`; surfaces:
  `widgetFiles`). A missing file keeps its row, marked,
  with the absence a stated problem. `resolve_widgets`
  never reads a file entry as a reading.
- **The host (`WidgetFile.qml`):** mirrors the
  upstream cards' mechanism — FileView reads the file
  as TEXT (watchChanges on; saving reloads), and
  `Qt.createQmlObject(text, slot, fileUrl)` builds it
  under the chip, whose `center` property is the
  panel's one shared `widgetCenter` object, so the
  widget resolves the bare identifier through its host
  chain exactly as upstream. Fail-on-the-widget (W13):
  a load error renders "line N: message" in the chip;
  a non-Item root renders "a widget has to be an
  Item"; a root with NEITHER title nor detail renders
  its nonconformance — the strip's one strictness
  beyond upstream, where the face is optional because a
  card has room for pure content (a strip chip IS its
  face; the deviation is named in the spec). The strip
  renders the contract's FACE (title + detail at the
  reading chips' caps and CT7 discipline, titleClicked
  wired when defined); the item is fully instantiated
  in an invisible slot — logic, timers, and the
  `opened` discipline live — and its visual tree is
  never parented into the header (the v0.3.2 geometry
  law). Full-content rendering belongs to card hosts.
- **Panel.qml:** `widgetCenter` (subset + superset,
  commented as such), `widgetReadings`,
  `stripWidgetFiles`, and a second strip Repeater of
  WidgetFile delegates under the same caps
  (Layout.maximumWidth 340, maximumHeight 26, clip).
- **Files carried (`widgets/`):** `fleet-state.qml`
  (ours — updates/services/heal readings as one file,
  guarding the `readings` extension so it degrades to a
  subset face on foreign hosts; declared in
  `widgets.json`), and upstream's `weather.qml` +
  `KLang.qml` UNMODIFIED as the compatibility proof
  (not declared in the live strip — W1/W14).

### The license holder, verified

SOM-DOC-11059 left kosmosoid's holder UNVERIFIED (its
fetched LICENSE text had dropped the copyright line).
Re-read from the raw LICENSE at the pin
`004e85622e1a99adc91559aef275a140eca2c1a0` on
2026-12-03: **MIT, Copyright (c) 2026 kosmosoid.** The
unmodified include is therefore permitted with
attribution; sha256 of both files is recorded in
`widgets/README.md` and asserted by the suite
(weather: `8b8a82d8…`).

### Verification (graded)

- **Suite:** 41 tests on the tree (31 + 10 new: file
  parsing/containment, probe rows incl. the
  missing-file statement, strip/center structure, the
  validator's file branch, and seven loader-harness
  verdicts). One existing structural test was repaired,
  not weakened: `test_open_lands_on_fleet_seat` sliced
  `open()`'s body to the first `function close()` in
  the file, which is now the center's contract stub —
  the slice is start-relative, the assertions unchanged.
- **The loader harness** (`tests/widget_harness.py`,
  the tree's real WidgetFile.qml under PySide6 +
  the qml-rig's stubs/types): a conforming fixture
  loads (face true, `titleClicked` invoked through the
  host and its effect read back); a broken fixture
  renders "line 7: Expected token `}'"; a faceless
  fixture states its nonconformance; a non-Item root
  states the Item rule; an upstream-shaped fixture
  loads against the subset alone (its detail flips
  with `center.opened`); a readings fixture receives
  its reading WITH its grade ("3" / "grade stale").
- **The compat proof:** upstream `weather.qml`,
  byte-unmodified, loads in this host — face
  "Weather" / "Amsterdam", `opens` true. Run with
  `opened: false` (no network) and the harness's
  `Quickshell.env` stub answering "", so its settings
  read takes its own load-failed fallback — the face
  shown is the widget's fallback place, stated as
  such. Our `fleet-state.qml` against fed readings:
  "6 updates pending" / "services 2/2 up · heal none
  recorded" — the absent grade's state word riding a
  file widget's face.
- **In situ:** the qml-rig rendered the real
  Panel.qml with this strip: the fleet-state chip
  renders in the header beside the reading chips, fed
  by the fixture probe's actual readings ("2 updates
  pen…" at the render's right edge — the strip's tail
  clips under the 1280-wide render's width pressure,
  the v0.3.2-intended failure mode; see Remainders).
  The render also required a FileView type in the
  rig: `qml-rig/rig_types.py` gained one (additive —
  a class + one registration), which the v0.3.3 line
  inherits. The harness subclasses the rig's Process
  to add the `exited` signal the real Quickshell.Io
  Process carries (upstream files handle `onExited`);
  the rig's own stub is untouched in that respect.
- **Coordination:** built on v0.3.2 (dfee97a); the
  v0.3.3 crew (render rig + hand-rolled switcher) had
  not landed when this shipped, and this diff is
  scoped to the widget loader/strip + spec + tests as
  briefed — the switcher is untouched, so whichever
  lands second rebases a small surface. Their
  untracked `chrome-proposal/` and `docs/` working
  files were left alone and are not in this commit.

### Remainders

- QML rendering of the strip on the real shell stays
  box-UNVERIFIED (the fleet's standing grade): the rig
  render and the harness are offscreen evidence, the
  OMEN remains the acceptance authority — in
  particular the `center` identifier resolution through
  the host chain, which the harness proves against the
  rig's engine and the box must confirm.
- Header width economics: the file chip adds one
  chip's width (~250px at current faces) to a header
  that already over-subscribes at narrow widths; the
  tail clips first, by design. If the box shows the
  identity or the verbs squeezed, the caps to widen
  are the chips', never the identity's floor.
- The rig's Style stub lacks `font.title` (weather's
  glyph sizes compute NaN offscreen — cosmetic, rig
  only; the real shell's Style is whole).
- A file widget's full visual content is not rendered
  anywhere yet: the strip shows faces by design (W13).
  A card seat for file widgets (desk or center) is a
  future surface decision, not this build.

## v0.4.1 — the render rig + the popup class removed (founder verdict on the v0.3.2 box pass, 2026-12-03 ~00:37 PT)

### The verdict and the method change

Founder, on the v0.3.2 box pass: the header is FIXED
(pinned top, the strip reads true, the identity on one
line) — but the switcher ComboBox opened as a giant
empty rectangle over the panel's top-left, the seat
row clipped ("Co…"), and the Fleet seat was still not
seen. "its still broken — i feel like we are doing
this terribly." Correct about the method: this line
shipped QML nobody had rendered; the founder's box
was the render test. That ends with this version.

**The law this build records: no fleet QML ships
unrendered again where the rig can see it.** A build
that changes Panel.qml renders it in the rig and READS
the PNGs as part of its record, the way this one does
below. The OMEN remains the acceptance authority for
the real shell (layer surfaces, fonts, the shell theme
are not modelled); the rig is the layout court —
geometry, presence, and text discipline are proven
here before a box pass is spent on them.

### Part 1 — the rig (~/workspace/omarchy-plugin/qml-rig/)

Route that worked: PySide6-Essentials 6.12.1 via pip
into a venv (the distro-qmlscene route was not needed).
One system library was missing (libEGL.so.1): the
libegl1 .deb came from the archive.ubuntu.com noble
pool and was EXTRACTED (not installed) into the rig's
syslibs/, with LD_LIBRARY_PATH set by rig.sh — the
TOOLS.md pattern. What the rig is:

- `rig_types.py` — the REAL Quickshell.Io types,
  registered from Python: Process drives a real
  QProcess (the panel's real bins run; the probe's
  JSON lands exactly as on the box), StdioCollector
  buffers and emits streamFinished(text) and carries a
  `text` property (both handler forms in the fleet
  resolve), SplitParser emits per-line, and FileView
  (added by the v0.4.0 crew) reads real files. One
  hard-won finding: a QML-file singleton named `Color`
  LOSES to QtQuick's built-in Color value type in stock
  resolution regardless of import order — the qs.Commons
  Color singleton is therefore registered from Python
  too, with the shell's dark-theme values approximated
  (layout evidence, never color authority).
- `stubs/` — the Quickshell singleton (execDetached
  logged), qs/Commons Style.qml, FloatingWindow.qml.
- `fixture.py` — a disposable fixture HOME: the
  conversation + preflight fixture plugins mirroring
  the test suite's registrations, stub services, and a
  preflight last-run, with preflight genuinely admitted
  through the real bin. `rig.sh` + `render.py` render a
  named panel at a named size to a PNG (offscreen +
  software backend; seats and the switcher state are
  drivable: `--seat`, `--switcher open`).

BEFORE renders (v0.3.2 bytes, read): at 1280×960 the
header pinned and the seat row completed — and the
header over-subscribed (verbs pushed off the right
edge, the identity clipped: the strip had no TOTAL
cap, only per-chip caps). The switcher-open drive hit
the settings ComboBox first and its popup rendered as
a giant blank white rectangle EVEN IN STOCK OFFSCREEN
CONTROLS — the popup class convicted in the rig
itself, its geometry derived from the hidden seat's
degenerate layout, not a shell quirk.

### Part 2 — the switcher, hand-rolled

The switcher ComboBox is gone. In its place, only
components already device-proven on the box: a toggle
Button in the header (same `id: switcher`, label =
the current target + ▾/▴) flipping `switcherOpen`,
and an IN-LAYOUT list under the seat row (Flickable,
height-capped at 264, internal scroll) whose rows are
the Fleet board's own pattern — selectable label +
the row's act as a button (Display / Admit / Update /
Install per row, derived in switcherTargets; a
package-route row carries none). Picking a row closes
the list. There is no popup anywhere in the switcher;
the popup-geometry defect class ceases to exist. The
Settings capture-kind ComboBox — the panel's only
other popup-class control — is five toggle buttons
now (highlighted = the current kind). The word
ComboBox survives in this tree only in comments.

Constraint treatment, completed: seat buttons and
header verbs carry Layout.minimumWidth floors (their
implicit width — they cannot be squeezed into "Co…"
again), the seat-row notice is height-capped + clipped,
and the widget strip is capped AS A WHOLE
(Layout.maximumWidth 560, clip): sized to the data
chips, with the v0.4.0 file-form chips clipping after
them at narrow widths and nothing clipping at the
founder's panel width — the strip degrades by clipping
itself, never by taking the identity's or the verbs'
width.

### Part 3 — verify, the rebase, tallies

AFTER renders from the shipped bytes (read):
`after-0.4.1-switcher-open-1920.png` — header pinned,
toggle up (▴), the strip reading, the identity on one
line, all five verbs present; the seat row complete
(Content/State/Fleet/Settings/Docs); the switcher
list OPEN IN LAYOUT with every row and its act button
(Admit for Conversation, Install ×6, package rows
buttonless); the Fleet board below it with every
row's button (Install / Admit / Open). 
`after-0.4.1-settings.png` — the kind picker as five
toggle buttons, fullscreen current. At 1280 the boards'
columns overflow horizontally instead of wrapping
(their row buttons sit past a 1280 window's edge; at
1920 all are present) — recorded as a narrow-width
observation, not fixed here; the founder's panel is
wide, and the brief's named items (header, seats,
switcher) hold at both widths.

Coordination during the build: v0.4.0 (the single-file
widget form) shipped from the v0.3.2 base @ 28790da
while this work was in flight, so this version is
v0.4.1, rebased onto 28790da. The rebase conflict was
one insertion point (their widget-center block, my
switcherOpen property) — resolved keep-both; the
strip cap's interaction with their file chips is the
one deliberate trade, recorded above and visible in
the renders. The other crew's uncommitted work was
never touched: this build ran in a worktree from
dfee97a. The design crew's chrome-proposal/ and docs/
are untouched.

Suite: 43/43 in the tree (41 v0.4.0 + 2 new guards:
the popup class stays out, the constraint floors and
the strip cap stay in); fresh-clone suite at the ship
record below.

### Remainders (named, not hidden)

- The keyboard-shortcuts popup remains a Popup — an
  explicit-geometry, in-window reference card the
  founder opens deliberately with the Keys verb; it is
  not the switcher class this version removes, and it
  has never shown the defect. Named here so the
  "no popup" claim stays exact: no popup in the
  SWITCHER, none in any picker.
- The rig does not model layer-shell, the shell's
  fonts, or the real theme colors; box acceptance of
  v0.4.1 is still the founder's pass. What the rig
  retires is the blind-ship: layout and presence are
  now proven before the box is asked.
- The 1280-wide board overflow (above) is owed a
  width-discipline pass of its own if narrow panels
  ever matter.

Ship record: tree suite 43/43 (no skips — the rig venv
and the sibling fleet trees are present beside the
workspace tree); fresh clone 43 ran, OK with 9
environment-gated skips (7 harness tests need the
qml-rig venv beside the tree, 2 need the real fleet
trees beside it — all 9 pass in the tree run).

## v0.5.0 — the capability form + the agent manifest (founder law, 2026-12-03 ~01:02 PT)

The founder's rule, verbatim, governing this build: "this
is how you can tell agents exactly the capabilities they
are allowed to do by being handed a capabilities uuid key
manifest — which itself can call the widgets within that
capability — so a capability invoked by an agent can
execute multiple actions but the agent cannot execute the
sub actions from the parent invocation individually."
Spec: CONTAINER-SPEC §12 (CP1–CP10), appended
augment-only after a .bk-v050 backup.

### The record shapes

- A CAPABILITY is a sealed composition declared beside
  the widget forms — `container.agentCapabilities` in a
  surface's registration, or `capabilities.json` in this
  tree for the fleet's own:
  `{capabilityId, name, title, detail, approvalClass,
  actions}`. The face follows the widget face grammar;
  `actions` are widget ids from the SAME owner's widget
  set, both forms composable (declaration readings and
  single-file QML). An action naming a widget the owner
  does not declare unseals the composition — the
  capability is not registered, the reason stated, the
  surface never refused (capability_report, the
  widget_report discipline). The capabilityId is a
  UUID-shaped PROVISIONAL id (K1) authored into the
  declaration; the registry never mints one silently.
  Shipped: `fleet-overview`
  (426b87ec-e077-8153-ba14-2ce48a8251a9) composing this
  tree's five widgets (updates, last-heal, services,
  activity, fleet-state), effective class clean.
- The REGISTRY (containerlib.capability_registry) is
  assembled at every read — own capabilities first, then
  admitted surfaces in discovery order — one record per
  id, a later duplicate a stated problem. Each record
  states its owner, surface, declared class, EFFECTIVE
  class and a classRaised flag. The registry issues,
  never resolves (CP3).
- A MANIFEST is a UUID-keyed record (PROVISIONAL) in the
  state dir's manifests.json naming an agent identity +
  the capability ids granted. The latest per agent is
  active; issuance (`container-capability issue`) is an
  operator act, receipted (`capability-manifest`), and
  refuses an unknown id whole — a manifest can only
  grant what the registry holds (CP8).

### The resolver — bin/container-capability

Verbs: `list` (the registry, operator view — actions
shown, marked INTERNAL), `manifest --agent` (the agent's
grants in the AGENT's view: id, name, face, effective
class — never the composition — plus dangling ids),
`issue`, `invoke <capabilityId> --agent <id>
[--human-present]`, `invoke-widget <widgetId> --agent
<id>` (the encapsulation refusal), `mint` (a fresh
PROVISIONAL id for an author). Resolution happens at
every invocation against the registry as it stands:
registry membership, manifest presence, grant, class —
each refusal receipted (`capability-refused`) with its
reason named.

### Encapsulation, enforced (CP5/CP6)

Execution composes the widgets in declaration order
under ONE invocation record (`capability-invoke`: agent,
capability, effective class, human-present flag). Each
sub-act is a child record (`capability-act`) parented to
the invocation id, carrying the widget id and its grade
— an act of the capability: no child receipt attributes
itself to the agent. Readings pre-resolve so a file
widget in the composition consumes the capability's
readings through center.readings; a file widget is
instantiated in the rig harness where the rig is present
(its face receipted), and states the rig's absence where
it is not — no fabricated faces, no invented effectors
(CP9). The result returned to the agent carries each
sub-act's form, grade and text — never a sub-act's
address. The whole invocation reads back through
`container-state session <invocationId>`.

### The class rule (CP7)

A widget's class defaults to clean; a widget declaration
may mark it `gated` (widget_report validates the value
on both widget forms). A capability's effective class is
the max of its declared class and its parts', computed
at registration and stated on the record. Sub-acts
execute under the capability's class, never the agent's.
A gated invocation without `--human-present` is refused,
receipted.

### Tests (headline first)

test_encapsulation_direct_widget_refused: an agent
holding mixed-bag is REFUSED `invoke-widget
verdict-gated` (reason names the capability it holds),
then invoking mixed-bag executes both widgets as
children — the readings really resolved (ping counted the
admitted conversation instance: "1"; the gated verdict
read its file: grade ok), the children carry parentId +
capabilityId and no agent attribution, the agent's
result carries no widget ids, the refusal is receipted,
and the timeline reads back [invoke, act, act]. Plus:
registry + class-max (declared clean + gated part →
gated, classRaised), the agent view hiding the
composition, grants enforced (wrong grant / no manifest
/ unknown id), gated-requires-human-present, manifest
tamper (a hand-written manifest granting an unregistered
id shows dangling and refuses at resolution; issuance
refuses it too), direct-widget uncomposed (a strip
reading, not an invocable unit) and unknown, the
file-widget capability executing (face receipted where
the rig is present, the absence stated where not), the
agentCapabilities admissibility shape, and the shipped
registry registering clean. Tallies at the ship record
below.

### Coordination + remainders

- The conversation panel is NOT edited: CP10 specs the
  agent-side seam (issue → invoke → read back) for the
  browser-lane crew to consume; that lane's eight tools
  are the named first candidate for declaration in this
  form.
- No Panel.qml change: the lane is registry, resolver
  and receipts; nothing new renders, so nothing new is
  owed a rig pass.
- PROVISIONAL everywhere: capability, manifest and
  invocation ids are local ids under K1 (CP2) — they key
  this host's records and claim no registry authority.
- A manifest is operator-written state; resolution
  trusts nothing in it beyond the agent's name (CP8) —
  but the store itself is a plain state file, like the
  instance store; hardening it is the substrate's
  question, not this lane's.

Ship record: tree suite 53/53 (43 v0.4.1 + 10 new
capability tests, no skips — the rig venv and the sibling
fleet trees are present beside the workspace tree);
fresh clone 53 ran, OK with 9 environment-gated skips
(7 harness tests need the qml-rig venv beside the tree,
2 need the real fleet trees — all 9 pass in the tree
run; the file-widget capability test runs in both,
asserting the receipted face in the tree and the stated
rig absence in the clone). Landing: build f5c72d7 +
records 455d229, pushed, ls-remote confirms main ==
HEAD.

## v0.5.1 — the convergence build: the hard header budget, the strip dedupe, the narrow boards (founder verdict on the v0.4.1 box pass, 2026-12-03 ~01:05 PT)

The founder's screenshot of the updated box: the seats
render (Content / State / Fleet / Settings / Docs), the
strip reads — and the header STILL over-subscribes. The
updates reading renders TWICE (the declared count chip
and the v0.4.0 fleet-state file chip saying the same
thing), the identity line is clipped at the right edge,
and the container verbs (Capture through Keys) are
pushed off the window entirely. His verdict: "the whole
container stack is not working." Every crew had solved
its slice; the row as a whole had no enforced budget.
This build is the budget. The brief froze the scope:
header only — no new features, no spec work. The build
is rebased onto v0.5.0 (414c66e), which landed
mid-flight and changed no Panel.qml byte.

### 1. The budget (layout law, Panel.qml headerRow)

The allocation order is FIXED: hex mark, switcher,
SURFACE verbs (Capture / Detach / Duplicate — moved
beside the switcher, the surface they act on; never in
the window-controls row again), the strip, the identity,
CONTAINER verbs (Keys, then Close last). Every element
but the strip and the identity is content-sized and
rigid: the verb groups pin minimum = preferred =
maximum = their implicit width, the switcher is capped
at 300 (floor 240), the hex is its 22.

The strip's width is BOUND, not negotiated:
`headerRow.stripBudget = max(0, min(560, headerRow.width
− (22 + 300 + surfaceVerbs.implicitWidth + 96 +
containerVerbs.implicitWidth + 8·Style.space(8))))` —
the remainder after the never-shed allocations are
reserved at their maximums and the identity at its
floor. The strip takes the bound as its preferred AND
maximum width with a zero minimum, and the chips'
minimums are zeroed too, so neither the strip nor its
content can take width from the verbs or push anything
off-window at any width ≥1024; what exceeds the bound
clips inside the strip, as before, now with the
arithmetic closed. The identity is the junior flexible
element: floor 96, and it ELIDES — a TextMetrics bound
to the line's own width and font shortens the text with
an ellipsis, so the identity can no longer be clipped
mid-glyph at the row's edge (the full session string
stays whole on the State seat). The wide-window case is
unchanged in shape: the strip stops at its 560 cap and
the identity absorbs the rest.

### 2. The dedupe rule (one reading, one face)

A declared widget and a file widget carrying the same
reading never both render: **the file form REPLACES the
declared form for that reading.** Carriage is read from
the widget file's own text — the reading ids it consumes
through the center's readings extension (`reading("id")`,
`readings["id"]`, `readings.id`) — by
`bin/widgetdedupe.py`, applied by the probe per
declaration set (the fleet set, and each surface's set;
carriage never crosses sets). A replaced declared row
carries `replacedBy`; the panel's strip renders
`stripChips` (the declared set minus replaced rows)
while the readings map still resolves from the FULL set,
so the file widget consumes the carried readings through
center.readings exactly as before — replacement is a
rendering rule, never a data cut. Every replacement is
a stated note in the probe's problems, never a silent
drop. Over the shipped tree: `fleet-state.qml` carries
updates, services, and last-heal, so those three
declared chips no longer render; the activity series
chip, carried by no file, still does. Pinned by
tests/test_header_budget.py at three levels: the unit,
the shipped registrations + widgets.json through the
real library, and the real probe end-to-end (a fixture
surface whose file widget consumes its declared reading
gets the replacement, stated).

### 3. The narrow boards (the v0.4.1 remainder, closed)

The Fleet board's column and the switcher list's column
now bind their width to their Flickable's width BY ID
(`fleetBoard.width`, `switcherList.width`). The A/B rig
record below carries a finding worth stating plainly:
rendered back-to-back on the same fixture, the v0.4.1
bytes overflow the board at 1280 (the intro text wraps
at its unwrapped width and runs off the edge; the rows'
act buttons sit past the window) while the budgeted
bytes wrap the board and land every button — the
board's overflow was DOWNSTREAM of the header's
over-subscription polluting the window's layout, not a
second defect. The by-id bindings pin the columns'
width structurally so the boards hold their discipline
in their own right.

### 4. The render record (the rig, all READ before ship)

Before (v0.4.1 bytes, fixture fleet):
`before-0.4.1-header-{1920,1440,1280,1024}.png` — at
1280 the identity is clipped ("somacomarchy.preflight ·
session 400c4a1…" cut at the edge), Capture alone peeks
at the right edge with Detach / Duplicate / Close /
Keys off-window, and the Fleet board overflows as
above; at 1024 the identity is nearly gone and no verb
survives.

After (this build's bytes):
`after-0.5.1-header-1920.png` — the full order on one
row; the updates reading appears ONCE, on the
fleet-state face ("2 updates pending · services 0/0 up
· tessera, …"); the identity whole; Keys and Close at
the right edge. `after-0.5.1-header-1440.png` — the
strip clips inside its bound, the identity elides
("somacomarchy.prefli…"), verbs whole.
`after-0.5.1-header-1280.png` — same, tighter: the file
chip's title clips inside the strip, the identity
elides, Keys / Close fully on-row.
`after-0.5.1-header-1024.png` — every never-shed
element on-row and whole at the narrowest width: hex,
switcher, Capture / Detach / Duplicate, the identity
elided, Keys, Close; the strip is a clipped sliver, by
design. `after-0.5.1-switcher-1280.png` — the switcher
open at 1280: rows and their act buttons inside the
list, internal scroll below. The Fleet seat at 1280
rides the header renders (the seat is the render's
view): the board wrapped, every row's act button on the
board.

### THE FREEZE

**After this build the header is CLOSED.** The budget,
the allocation order, and the dedupe are the header's
final form under this programme; any future header
change — a new element, a moved verb, a wider strip —
requires a founder order, and arrives as its own build
with its own render record. Crews do not reopen the
header as a side effect of other work.

Ship record: tree suite 66/66 (53 in
tests/test_container.py, one pin amended — the strip
placement pin now states the budget's order; 13 new in
tests/test_header_budget.py), no skips; fresh clone 66
ran, OK with 9 environment-gated skips (7 harness tests
need the qml-rig venv beside the tree, 2 need the real
fleet trees — all 9 pass in the tree run; the new
header-budget suite runs in both, no skips). Landing:
build 08256f0 + this record, pushed, ls-remote confirms
main == HEAD. The fleet index row bump is Witness's
act, per the brief. Device pass remains the founder's:
the rig verifies in-window layout only — layer-shell,
the box's font metrics, and the theme are OMEN-02's to
confirm, and the panel's own Update button is his
choice point under the standing push rule.

## v0.5.2 — the fleet registration pass + the probe's index refresh (founder box evidence, 2026-12-03 ~01:24 PT)

Two halves, one cause: the founder's box pass showed the
container's Fleet seat listing every panel except
Conversation as "installed-unregistered — no
chat-surface.json — not a registered surface", at current
versions (Tessera 0.12.0, RYD 0.5.0, Memory 0.2.0, Forma
0.3.0, Manager 0.1.0). The panels' repos had never shipped
the registration admission reads (SOM-DOC-11054), so no
update could ever make them hostable. And the same board
read conversation's index version as 0.4.5 while the index
repo said 0.4.6: the probe graded against this tree's
shipped snapshot, refreshed only per release.

**The registration pass** (each panel its own release;
records in their trees): tessera v0.12.1, removeyourdata
v0.5.1, imbuuid-mem v0.2.1, forma v0.3.1, manager v0.1.2.
Each gains a `chat-surface.json` + a `Content.qml` in the
fleet's established contained shape (gloss-first standing
from the panel's own probe, its own verbs for its acts,
the SOM-DOC-11058 map declared in full — the authored maps
in `keybindings/` are the source). Honest ceilings,
per panel:

- tessera: detach/duplicate/artifacts (serve log). No chat
  fields — not a 11018 host; the serve lifecycle act
  (tessera-serve start/stop, Ctrl+Shift+S) rides the seat.
- removeyourdata: detach/duplicate only. No adapter (its
  11017 wire shape is not the hub runner's block shape —
  stated in its IMBUEMENT.md), no artifacts (the
  counts-only pole), no `chat` capability. Its real chat
  fields (surface/threadKey `ryd`, modes ask/drive, kind
  engine-command) are declared.
- imbuuid-mem: detach/duplicate/artifacts (mem-export's
  `export-*.jsonl`; mem.db deliberately not an artifact).
  No chat fields — the persistence layer is not a host
  (11018 §4); the optional routed memory adapter is
  declined with its reason (the hub calls with no query;
  retrieval needs one).
- forma: detach/duplicate/artifacts/chat — the full 11018
  §1 registration (adapter `bin/forma-chat context`,
  verified to answer the hub's block shape), artifacts
  install.json + chat-thread.jsonl + runs/*.receipt.json.
- manager: detach/duplicate/artifacts (the fetched index,
  `repo/fleet.json`). No apply-all anywhere (KB8).

**The index refresh** (this tree, data path only — the
header is frozen and untouched): `fleet_index()` now
resolves through a provenance ladder, computed once per
process — an env-pinned file (CONTAINER_FLEET_INDEX, no
fetch, never stale) → a live fetch of the index repo's
fleet.json (CONTAINER_FLEET_INDEX_URL, default the
somacomarchy-plugins raw URL; a file:// URL works),
cached into the state dir (`fleet-index-cache.json`) →
the cache, stale with its fetch time → the shipped
snapshot, stale. `fleet_index_status()` carries
{source, stale, fetchedAt, reason}; the probe emits it as
`fleetIndex`, `bin/container-fleet` prints it, Probe.qml
exposes it, and the Fleet seat (not the header) renders
one staleness line when stale. The shipped snapshot is
also refreshed with this release (the index as of this
pass, with the five panels at their new versions). Four
new tests grade the ladder: fetch-on-run + cache write,
stale cache on failure, stale shipped on total failure,
override never fetches.

**Proof**: the probe run against a fixture plugins dir
holding the five updated trees (plus conversation,
preflight, and this tree) grades all five REGISTERED —
they land in `surfaces`, not `notAdmitted` — and
`bin/container-admit` admits each against its declared
ceiling (the fixture run is recorded with the ship).
Rig renders of the switcher/Fleet seat over the fixture
fleet are in the qml-rig renders for this version.

Ship record (v0.5.2): tree suites on final bytes —
tests/test_container.py 57/57 (53 prior + 4 new index-
refresh tests), tests/test_header_budget.py 13/13, no
skips. Fresh clone: 57 ran, OK with the 9 designed
environment-gated skips (rig venv + sibling fleet trees;
all pass in the tree run) + 13/13 header-budget. The five
panels' own suites: tessera 26/26, removeyourdata 53/53,
imbuuid-mem 50/50, forma 54/54, manager 21/21 — in tree
and again in fresh clones of the pushed heads.

Probe proof (fixture plugins dir, the five real updated
trees + conversation + preflight + this tree, hermetic
state): probe `surfaces` = conversation, forma, manager,
memory, preflight, ryd, tessera; `notAdmitted` empty;
fleet rows for all five = registered with the admit act;
`bin/container-admit` admitted each against exactly its
declared ceiling; an over-request (forma + capture) was
refused, not clamped (CT13); the artifact doors listed
tessera's serve.log, memory's export file, forma's
install.json + a run receipt, manager's repo/fleet.json,
and ryd's empty set (none declared).

Rig renders, READ: renders/after-0.5.2-fleetseat-1920.png
(the board: all five registered/admitted with their acts;
forma displayed with Capture greyed — its ceiling on the
face), renders/after-0.5.2-switcher-1920.png (the
switcher list: both instances + Admit rows for the other
five surfaces). One rig limitation named: Loader-hosted
content components do not paint in the offscreen rig —
the conversation surface's own device-proven Content.qml
shows the same blank content seat in this harness, so
the five new Content.qml files' rendering grade remains
the box's, as their headers state. The Fleet seat's
staleness line did not render in the fixture because the
fixture pins the index by env override (never stale, by
design); its binding is covered by the probe's fleetIndex
field and the suite.

Landing: build 8397dad + this record, pushed, ls-remote
confirms main == HEAD. The fleet index row bumps (the
five panels + container 0.5.2) are Witness's act.

## QML load gate — v0.5.3 (2026-12-03)

- **The gate (fleet law).** Founder order, 2026-12-03
  ~04:28 PT: every panel ships with a load gate, after
  somacomarchy.forma's panel failed to launch on the
  founder's box for a type-mismatched QML initializer no
  structural test could see (forma 0.4.3 proved the
  pattern). `tests/qml_load_gate.py` loads Panel.qml and Service.qml
  under a real Qt6 runtime — the fleet qml-rig's venv,
  stubs and registered types, the surfaces' own processes
  running against a fixture HOME — captures every Qt
  warning, and fails on any invalid-assignment warning
  or any surface that errors or fails to create.
  `tests/test_container_qml_gate.py` drives it from the suite (stated
  skip when no rig is reachable, the fleet discipline).
- **Result.** First run on the v0.5.2 bytes convicted
  Service.qml — `IpcHandler is not a type`, the service
  failed to create. Root cause was the RIG, not the
  panel: the real shell exports IpcHandler from the
  Quickshell module (the service imports Quickshell
  only), and the rig registered no IpcHandler at all.
  Fixed at the root in the rig: `rig_types.py` now
  registers an IpcHandler type (load surface only; IPC
  dispatch is not modelled and stays the box's grade)
  under both Quickshell.Io and Quickshell. After the
  rig fix: PASS — both surfaces created, zero errors,
  zero invalid assignments. One recorded warning, a rig
  artifact: Panel.qml's `fontFamily` reads
  `Style.font.family`, which the rig's Style stub does
  not carry. No plugin QML changed. (The container
  carries no Content.qml of its own — it hosts other
  surfaces' — so the gate loads the two surfaces that
  are its own.)
- **Grades, honestly.** Suite tally in the ship record.
  The gate proves the surfaces INSTANTIATE under a real
  Qt runtime; layout, look and feel on the device remain
  the founder's box grade, as every wave before.
