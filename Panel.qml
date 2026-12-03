// Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons

// somacomarchy.container panel: the ONE panel container
// (SOM-DOC-11054; built as SOM-DOC-11056). Every admitted
// surface renders as content inside this window under a common
// header; surfaces shed their own windows while contained.
//
// The shell contract, mirrored from the fleet's panels: a panel
// entry point is an Item exposing open(payloadJson) and
// close(), owning its own FloatingWindow; a user-initiated
// close is reported back through the injected `shell` facade.
//
// Header (CT1-CT6): the hex mark, the switcher — since
// v0.2.0 the fleet-aware switcher: admitted instances,
// admissible surfaces not yet instanced, and every remaining
// fleet row greyed with its state (installed-unregistered,
// not-installed, package-route), the greyed fleet rows being
// select-to-act through bin/container-fleet. The God's View
// itself is the Fleet seat (v0.3.1): the switcher stayed an
// instance switcher — the fleet board is its own seat beside
// Content and State, every fleet row rendered with its
// state, its version pair, and its act as a real button
// (containerlib.fleet_action derives the offer; the button
// rides bin/container-fleet act) — the
// displayed instance's panel id and session UUID, and the
// container verbs — Capture (CT8, the conversation surface's
// Omasnap route via bin/container-capture), Detach (CT9: the
// surface's own panel summoned by its door; the instance stays
// admitted), Duplicate (CT12: a second admission, never a
// copy), Close. The header also carries the shortcuts popup
// (founder addition, 2026-12-02 ~22:18 PT): the global keymap
// (keys.json — the shipped copy of the SOM-DOC-11058 global
// map, declared as data) over the displayed instance's own
// declared map (its registration's container.keys, read at
// the full KB2 shape: context renders as a qualifier on the
// row, shadows as the KB6 note; declaration problems are
// stated in the popup's panel section, never fatal);
// switching instances swaps the popup's panel section, and a
// panel that declares no keys gets the global map alone, stated
// plainly in the popup.
//
// The header also carries the widget strip (§11, v0.3.0):
// right of the surface verbs, before the identity line —
// the fleet widgets (this tree's widgets.json, the host's
// own declaration) followed by the displayed instance's
// declared widgets (its registration's container.widgets). A widget
// is a reading, not a decoration: the probe resolves each
// declaration against the records and verbs its source
// names, and the strip renders the value with its grade on
// its face — a source that cannot be read renders the
// grade's state word, never a fabricated number. Series
// widgets render a sparkline drawn from the container's
// record log. Chip text is read-only TextEdit with
// selectByMouse like all chrome text (CT7); the strip's
// geometry allows it — each chip is a short row of two
// TextEdits and a canvas, all selectable or drawn, nothing
// clipped.
//
// v0.4.0 adds the strip's second citizen (§11, W10–W14):
// the single-file QML widget, hosted beside the readings.
// A file-form entry in a registration (or in this tree's
// widgets.json) names one QML file in the declaring tree,
// written against the harvested contract's portable
// subset — title / detail / titleClicked() plus the
// center object's opened, foreground, accent, fontFamily,
// textFamily, openUrl (SOM-DOC-11059/11060). WidgetFile.qml
// loads the file's text, injects this panel's center (the
// portable subset EXACT, plus our additive extensions:
// surface, sessionUuid, readings — the probe's resolutions
// by id, grades attached, so a file widget consumes
// receipted data under the same reading rule), and renders
// the contract's face in the chip; a broken or
// nonconforming file renders its error on its own chip.
//
// v0.3.2 corrects that geometry claim, on device evidence
// (OMEN-02, 2026-12-03 ~00:31 PT): the strip as shipped in
// v0.3.0 carried NO layout constraints, and the header's
// one flexible element — the identity line, Layout.fillWidth
// with wrapMode Wrap and no floor — absorbed the whole
// deficit when the row over-subscribed under the box's font
// metrics. Squeezed to a sliver, the identity wrapped its
// unbreakable session string a character per line, its
// height exploded, the header row grew to fill the window,
// and the seat row and the content were pushed out of the
// window entirely. The strip's readings were true; the
// geometry was the defect. The discipline now, all of it
// pinned by the suite's structural guards: every TextEdit
// in the header is single-line (NoWrap) and height-capped
// at one line; the strip's chips are width-capped; the
// identity line keeps fillWidth but with a minimum width,
// so an over-subscribed header degrades to clipped chip or
// identity text — never to a collapsed column; the header
// row itself carries a height cap. A generic open also
// lands on the Fleet seat since v0.3.2 (see open()).
//
// v0.5.1 is the CONVERGENCE build — the header's last
// word, under a founder freeze (BUILD.md records it:
// after this build the header is CLOSED; future header
// changes require a founder order). The v0.4.1 box pass
// (2026-12-03 ~01:05 PT) showed the row STILL
// over-subscribing — the updates reading rendered twice
// (the declared chip and the fleet-state file chip), the
// identity clipped at the right edge, the container verbs
// off the window — because each build had budgeted its
// own slice and the row as a whole had no budget. Now it
// does (see headerRow.stripBudget): a fixed allocation
// order — hex mark, switcher, surface verbs, strip,
// identity, container verbs — with the strip's width
// BOUND to the remainder after the never-shed allocations
// are reserved, the identity eliding instead of clipping,
// and the strip deduplicated (one reading, one face: a
// reading a file widget carries renders on the file's
// face only, bin/widgetdedupe.py). The Fleet board and
// the switcher list also wrap to their Flickable's width
// at narrow widths instead of overflowing horizontally.
//
// v0.4.1 removes the popup class and changes the method.
// On the founder's box the v0.3.2 header was fixed, but the
// switcher's ComboBox popup rendered as a giant empty
// rectangle over the panel's top-left and the Fleet seat
// still went unseen behind it (2026-12-03 ~00:37 PT). A
// ComboBox popup is a separate surface whose geometry the
// shell derives from layout state; nothing in this tree
// controls that geometry, so the control had to go. The
// switcher is now a toggle button in the header and an
// in-layout list under the seat row, built from the Fleet
// board's own row pattern (selectable label + act button);
// the Settings capture-kind picker is five toggle buttons
// for the same reason. NO ComboBox remains in this panel,
// and no popup window exists anywhere in the switcher. The
// seat buttons and the header verbs carry minimum-width
// floors, the notice is height-capped, and the widget
// strip is capped as a whole — the constraint treatment,
// applied to every flexible or squeezable element the rig
// showed at risk.
//
// OPEN-6 (the loading mechanism): the container instantiates
// the displayed surface's declared content component with a
// QML Loader, by absolute file path into the surface's own
// plugin tree, and hands it a `containerContext` object
// (surface, panelId, instanceId, sessionUuid, plugin root,
// capabilities). A QML component resolves its sibling types
// and its Qt.resolvedUrl paths against its OWN directory, so
// the surface's content drives its own bins exactly as its
// standalone panel does. This is true content hosting, not
// window docking; see BUILD.md for the evidence and the grade.
//
// Every text element in this chrome is a read-only TextEdit
// with selectByMouse (CT7) — no plain Text carries content.
//
// The conversation box (CT25-CT28) is docked below the content:
// bound to the displayed instance (its binding line names the
// panel id), it sends through the conversation surface's own
// ask path only (bin/conversation-ask in that surface's tree),
// addressing the displayed surface through the decision seam's
// explicit-address rule when the displayed surface is not the
// conversation surface itself. Each ask receipts under the
// displayed instance's session UUID.
//
// Rendering grade (the method changed in v0.4.1): this
// file is RENDERED before it ships — the fleet's offscreen
// rig (~/workspace/omarchy-plugin/qml-rig/) loads it under
// a real Qt6 runtime against stub shell services and real
// probe data, and the before/after PNGs are read as part of
// the build record (BUILD.md names them). The rig verifies
// in-window layout; it does not model the shell's layer
// surfaces, its fonts, or its theme, so the OMEN remains
// the acceptance authority for the real shell — but no QML
// in this tree ships unrendered where the rig can see it.
Item {
  id: root

  property var shell: null
  property bool closingFromHost: false
  readonly property bool opened: window.visible
  property string notice: ""

  readonly property string pluginDir: {
    var url = String(Qt.resolvedUrl("."))
    return url.replace(/^file:\/\//, "")
  }
  readonly property string admitPath: pluginDir + "bin/container-admit"
  readonly property string statePath: pluginDir + "bin/container-state"
  readonly property string receiptPath: pluginDir + "bin/container-receipt"
  readonly property string capturePath: pluginDir + "bin/container-capture"
  readonly property string artifactsPath: pluginDir + "bin/container-artifacts"
  readonly property string docsPath: pluginDir + "bin/container-docs"
  readonly property string fleetPath: pluginDir + "bin/container-fleet"
  readonly property string updateCheckPath: pluginDir + "bin/container-update-check"
  readonly property string updatePath: pluginDir + "bin/container-update"

  Probe {
    id: probe
    intervalSec: 15
  }

  // View state: "content" (the displayed instance's component
  // plus its artifact door), "state" (the container's own
  // truth: identity, instances, the fleet states, records, the
  // session lookup), "fleet" (the God's View board: every
  // fleet row with its state, version pair, and act), "settings"
  // (the container's own panel controls), or "docs" (the files
  // this tree ships). Settings and Docs are their own seats
  // since v0.2.0 — they sat inside State in v1 and the founder
  // asked why they were there; Fleet is its own seat since
  // v0.3.1 — it sat inside State as a text list and the
  // founder reported there was no God's View to be found.
  property string view: "content"

  // Seat selection — the buttons and the seat chords
  // (Ctrl+Alt+Shift+1-5, declared order) are the same act.
  // Showing a seat refreshes what it reads: State runs its
  // update check, Fleet re-probes the board, Docs loads its
  // list. The seat chords live in the container's Ctrl+Alt
  // family (KB5): Alt+<n> is the panel tab grammar (KB8a)
  // and the global map claiming it would collide with every
  // panel map in both audits — the coordination is recorded
  // in the SOM-DOC-11058 record (KEYBINDINGS.md).
  function showSeat(name) {
    view = name
    if (name === "state" && !updateCheck) runUpdateCheck()
    else if (name === "fleet") probe.refresh()
    else if (name === "docs" && docsList.length === 0)
      loadDocs()
  }

  // One Fleet-seat row's act: the button IS the tap; the act
  // rides bin/container-fleet act like the switcher's greyed
  // rows, and fleetActProcess reports and re-probes.
  function fleetRowAct(row) {
    if (!row || !row.action || !row.action.kind) return
    fleetActProcess.command = [fleetPath, "act",
                               String(row.panelId)]
    fleetActProcess.running = true
  }

  // The displayed instance and its surface registration, from
  // the probe (the verbs' persisted truth — never re-derived
  // here beyond lookup).
  readonly property var displayed: probe.displayed
  readonly property var displayedSurface: probe.surfaceOf(displayed)
  readonly property string displayedPanelId: displayed
    ? String(displayed.panelId || "") : ""
  readonly property string displayedSession: displayed
    ? String(displayed.sessionUuid || "") : ""
  readonly property string sessionShort: displayedSession
    ? displayedSession.substring(0, 8) + "…" : "—"

  // The header widget strip (§11): the fleet widgets (the
  // probe's resolved readings of this tree's own
  // widgets.json) first, then the displayed instance's
  // surface widgets from its registration.
  readonly property var stripWidgets: {
    var out = []
    var fleet = probe.fleetWidgets || []
    for (var i = 0; i < fleet.length; i++) out.push(fleet[i])
    var surf = displayedSurface
    if (surf && Array.isArray(surf.widgets))
      for (var j = 0; j < surf.widgets.length; j++)
        out.push(surf.widgets[j])
    return out
  }

  // The strip's RENDER model (v0.5.1 dedupe): stripWidgets
  // minus the readings a file widget carries. A carried
  // reading renders on the file's face only — the declared
  // chip never shows the same reading twice (the founder's
  // box, 2026-12-03 ~01:05 PT: "updates pending" as the
  // declared count chip AND as the fleet-state file chip).
  // The full stripWidgets set still feeds widgetReadings
  // below: the file widget consumes the carried readings
  // through center.readings, so replacement is a rendering
  // rule, never a data cut.
  readonly property var stripChips: {
    var out = []
    for (var i = 0; i < stripWidgets.length; i++)
      if (!stripWidgets[i].replacedBy)
        out.push(stripWidgets[i])
    return out
  }

  function widgetColor(grade) {
    if (grade === "ok") return Color.foreground
    if (grade === "stale") return Color.accent
    return Qt.darker(Color.foreground, 1.7)
  }

  // The strip's file-form widgets (§11 W10): the fleet
  // files (this tree's widgets.json) first, then the
  // displayed instance's surface files from its
  // registration — the same order as the readings.
  readonly property var stripWidgetFiles: {
    var out = []
    var fleet = probe.fleetWidgetFiles || []
    for (var i = 0; i < fleet.length; i++) out.push(fleet[i])
    var surf = displayedSurface
    if (surf && Array.isArray(surf.widgetFiles))
      for (var j = 0; j < surf.widgetFiles.length; j++)
        out.push(surf.widgetFiles[j])
    return out
  }

  // The readings by id, for the center superset (W12):
  // a file widget consumes the strip's receipted data
  // through center.readings, each reading whole — value
  // and grade together, never the value alone.
  readonly property var widgetReadings: {
    var map = {}
    for (var i = 0; i < stripWidgets.length; i++)
      map[stripWidgets[i].id] = stripWidgets[i]
    return map
  }

  // THE CENTER (W11/W12) — the object a hosted widget
  // file reads as the bare identifier `center`.
  //
  // The PORTABLE SUBSET is exact — same names, same
  // meanings as both upstream hosts (SOM-DOC-11060):
  //   opened      the host surface is up and looking
  //               (here: this container's window is
  //               visible; the desk host's meaning is an
  //               uncovered workspace, the center host's
  //               an open panel — the discipline is one:
  //               poll only while seen)
  //   foreground  the host's foreground color
  //   accent      the host's accent color
  //   fontFamily  the host's glyph font family
  //   textFamily  the host's text font family
  //   openUrl     open an http(s) URL externally
  // A file using only the subset (and title / detail /
  // titleClicked on its root) is portable across the
  // desktop host, the notification-center host, and this
  // container unchanged.
  //
  // Additive beyond the subset, clearly ours: surface
  // (the displayed surface's identity), sessionUuid (the
  // displayed instance's session), readings (above).
  // carrying / close() are the NOTIFICATION-CENTER host's
  // extras, not the subset and not ours: they are stubbed
  // (carrying never true, close() a no-op — this host has
  // no per-widget dismissal) so a center-shaped file still
  // loads here; a file that depends on their behavior is
  // center-only, as it is on the desk host.
  property QtObject widgetCenter: QtObject {
    readonly property color foreground: Color.foreground
    readonly property color accent: Color.accent
    readonly property string fontFamily: Style.font.family
    readonly property string textFamily: "Liberation Sans"
    readonly property bool opened: root.opened
    function openUrl(url) {
      if (/^https?:\/\//i.test(String(url)))
        Qt.openUrlExternally(url)
    }
    property bool carrying: false
    function close() {}
    readonly property var surface: root.displayedSurface
      ? {"panelId": root.displayedPanelId,
         "surface": String(
           root.displayedSurface.surface || ""),
         "displayName": String(
           root.displayedSurface.displayName || "")}
      : null
    readonly property string sessionUuid:
      root.displayedSession
    readonly property var readings: root.widgetReadings
  }

  // The switcher list's open state (v0.4.1): the switcher
  // is a toggle button in the header and this list in the
  // layout — no popup anywhere in it (see the note at the
  // top of this file).
  property bool switcherOpen: false

  // The switcher model — the fleet, whole (v0.2.0; the
  // God's View board itself is the Fleet seat, v0.3.1).
  // Open instances first, then admissible surfaces with
  // no open instance as "+ name" admit entries, then every
  // remaining fleet row GREYED with its state in the label:
  // installed-but-unregistered and not-installed rows are
  // select-to-act (the selection is the founder's tap:
  // container-fleet installs the missing, or runs the update
  // of a panel whose published repo carries the registration
  // its installed copy predates); package-route rows are
  // named and inert. The container's own row (state "host")
  // and rows already covered above are not repeated.
  readonly property var switcherTargets: {
    var out = []
    var i, s, r
    for (i = 0; i < probe.openInstances.length; i++)
      out.push({kind: "instance",
                id: probe.openInstances[i].instanceId,
                act: probe.openInstances[i].instanceId
                       === probe.displayedId ? "" : "Display",
                label: String(probe.openInstances[i].displayName
                              || probe.openInstances[i].surface)
                       + " · " + String(
                           probe.openInstances[i].sessionUuid
                           || "").substring(0, 8)})
    for (s = 0; s < probe.surfaces.length; s++) {
      var has = false
      for (i = 0; i < probe.openInstances.length; i++)
        if (probe.openInstances[i].surface
            === probe.surfaces[s].surface) has = true
      if (!has)
        out.push({kind: "admit", surface: probe.surfaces[s].surface,
                  act: "Admit",
                  label: "+ " + String(probe.surfaces[s].displayName
                                       || probe.surfaces[s].surface)})
    }
    for (r = 0; r < probe.fleet.length; r++) {
      var row = probe.fleet[r]
      var nm = String(row.name || row.panelId || "")
      if (row.state === "installed-unregistered")
        out.push({kind: "fleet-act", grey: true,
                  panelId: String(row.panelId),
                  act: "Update",
                  label: nm + " — installed, cannot be hosted yet"})
      else if (row.state === "not-installed")
        out.push({kind: "fleet-act", grey: true,
                  panelId: String(row.panelId),
                  act: "Install",
                  label: nm + " — not installed · select to install"})
      else if (row.state === "package-route")
        out.push({kind: "package", grey: true,
                  panelId: String(row.panelId),
                  act: "",
                  label: nm + " — package route"})
    }
    return out
  }
  readonly property var switcherLabels: switcherTargets.map(
    function (t) { return t.label })
  readonly property int switcherIndex: {
    for (var i = 0; i < switcherTargets.length; i++)
      if (switcherTargets[i].kind === "instance"
          && switcherTargets[i].id === probe.displayedId) return i
    return -1
  }

  // Content Loader state.
  property string loadedForInstance: ""
  property string contentError: ""

  // Artifact door state.
  property var artifacts: []
  property string artifactText: ""
  property string artifactName: ""
  property string artifactNotice: ""

  // Conversation box state.
  property var pendingAsk: null
  property string liveReply: ""
  property int askElapsed: 0
  readonly property string askPath: probe.conversation
    && probe.conversation.root
    ? String(probe.conversation.root) + "/bin/conversation-ask" : ""
  readonly property var boxThread: {
    var m = probe.thread.slice()
    if (pendingAsk) m.push(pendingAsk)
    return m
  }

  // State view state.
  property var updateCheck: null
  property bool updateBusy: false
  property string updateVerdict: ""
  property var docsList: []
  property string docsCurrent: ""
  property string docsText: ""
  property string sessionLookup: ""
  property var sessionResult: null

  // Settings field working copies (persisted through
  // bin/container-state on Save — panel controls only).
  property string captureDirField: ""
  property string exportDirField: ""
  property bool settingsLoaded: false

  Timer {
    interval: 1000
    repeat: true
    running: root.pendingAsk !== null
    onTriggered: root.askElapsed = root.askElapsed + 1
  }

  function open(payloadJson) {
    // A generic open lands on the Fleet seat (v0.3.2).
    // Every arrival at this door is generic: the bar
    // widget's panels entry toggles the plugin with no
    // payload, the door (omarchy-shell
    // somacomarchy.container open) summons with an empty
    // payload ("{}"), and no invocation anywhere names a
    // target instance — instance display is an in-panel act
    // (container-state display, the Fleet board's Open), not
    // a summon shape. There is therefore no distinguishing
    // signal to read in payloadJson, and the God's View
    // board is the landing the founder asked the bar entry
    // for. An in-panel fleet admit/open still lands on the
    // instance's Content seat (fleetActProcess), and the
    // seat buttons and chords move from Fleet as usual.
    root.showSeat("fleet")
    window.visible = true
    probe.refresh()
  }

  function close() {
    closingFromHost = true
    window.visible = false
    closingFromHost = false
  }

  function requestClose() {
    if (shell && typeof shell.hide === "function")
      shell.hide("somacomarchy.container")
    else window.visible = false
  }

  function applySettings() {
    if (settingsLoaded || !probe.settings) return
    settingsLoaded = true
    captureDirField = String(probe.settings.captureDir || "")
    exportDirField = String(probe.settings.exportDir || "")
  }

  property string lastDisplayedId: ""

  onDisplayedChanged: {
    // Switching instances rebinds everything instance-shaped:
    // the content component, the artifact door, the box. The
    // probe re-parses every tick, so guard on the instance id —
    // a refresh of the SAME instance changes nothing here.
    var id = displayed ? String(displayed.instanceId) : ""
    if (id === lastDisplayedId) return
    lastDisplayedId = id
    root.loadContent()
    root.artifacts = []
    root.artifactText = ""
    root.artifactName = ""
    root.artifactNotice = ""
    if (displayed) root.refreshArtifacts()
  }

  function loadContent() {
    if (!displayed || !displayedSurface) {
      contentLoader.source = ""
      loadedForInstance = ""
      return
    }
    if (loadedForInstance === displayed.instanceId) return
    loadedForInstance = String(displayed.instanceId)
    contentError = ""
    contentLoader.source = ""
    contentLoader.source = "file://"
      + String(displayedSurface.contentPath)
  }

  function onContentLoaded() {
    if (!contentLoader.item) return
    if ("containerContext" in contentLoader.item) {
      contentLoader.item.containerContext = {
        surface: String(displayed.surface),
        panelId: displayedPanelId,
        instanceId: String(displayed.instanceId),
        sessionUuid: displayedSession,
        pluginRoot: String(displayedSurface.root),
        capabilities: displayed.capabilities || []
      }
    }
  }

  // ---- container verbs (each Process below is one verb) ----

  function switcherPicked(index) {
    var t = switcherTargets[index]
    if (!t) return
    root.switcherOpen = false
    if (t.kind === "admit") {
      admitProcess.command = [admitPath, "admit", "--surface",
                              t.surface, "--via", "switcher"]
      admitProcess.running = true
    } else if (t.kind === "fleet-act") {
      fleetActProcess.command = [fleetPath, "act", t.panelId]
      fleetActProcess.running = true
    } else if (t.kind === "package") {
      notice = "package route — that panel arrives by its own "
        + "installer, never a plugin add"
    } else if (t.id !== probe.displayedId) {
      displayProcess.command = [statePath, "display", t.id]
      displayProcess.running = true
    }
  }

  function duplicateDisplayed() {
    if (!displayed) return
    admitProcess.command = [admitPath, "admit", "--surface",
      String(displayed.surface), "--via", "duplicate",
      "--of-instance", String(displayed.instanceId)]
    admitProcess.running = true
  }

  function closeDisplayed() {
    if (!displayed) return
    closeProcess.command = [admitPath, "close", "--instance",
                            String(displayed.instanceId)]
    closeProcess.running = true
  }

  function detachDisplayed() {
    if (!displayed) return
    Quickshell.execDetached(["omarchy-shell", displayedPanelId,
                             "open"])
    receiptProcess.command = [receiptPath, "--session",
      displayedSession, "--act", "detach", "--surface",
      String(displayed.surface), "--summary",
      "detached " + displayedPanelId
      + " to its own panel (door summon); the instance stays "
      + "admitted"]
    receiptProcess.running = true
    notice = "detached — " + displayedPanelId
      + " summoned as its own panel"
  }

  function captureNow() {
    if (!displayed) return
    captureProcess.command = [capturePath,
      String(probe.settings && probe.settings.captureKind
             || "fullscreen"),
      "--session", displayedSession, "--surface",
      String(displayed.surface)]
    captureProcess.running = true
  }

  function refreshArtifacts() {
    if (!displayed) return
    artifactsProcess.command = [artifactsPath, "--surface",
                                String(displayed.surface)]
    artifactsProcess.running = true
  }

  function openArtifact(name) {
    artifactReadProcess.command = [artifactsPath, "--surface",
      String(displayed.surface), "read", name]
    artifactReadProcess.running = true
  }

  function exportArtifact(name) {
    artifactExportProcess.command = [artifactsPath, "--surface",
      String(displayed.surface), "export", name,
      "--session", displayedSession]
    artifactExportProcess.running = true
  }

  function receipt(act, summary) {
    if (!displayed) return
    receiptProcess.command = [receiptPath, "--session",
      displayedSession, "--act", act, "--surface",
      String(displayed.surface), "--summary", summary]
    receiptProcess.running = true
  }

  // ---- the conversation box (CT25) ----

  function askNow() {
    var text = boxInput.text.trim()
    if (text === "" || pendingAsk) return
    if (!displayed) {
      notice = "no instance is displayed — admit a surface first"
      return
    }
    if (askPath === "") {
      notice = "the conversation surface is not installed — "
        + "the box has no ask path"
      return
    }
    var wire = text
    if (String(displayed.surface) !== "conversation")
      wire = String(displayed.surface) + ": " + text
    pendingAsk = {prompt: text, reply: "", pending: true,
                  failed: false, ts: ""}
    liveReply = ""
    askElapsed = 0
    boxInput.text = ""
    receipt("ask", "ask from the container box, bound to "
      + displayedPanelId + ": " + text.substring(0, 80))
    askProcess.command = [askPath, wire]
    askProcess.running = true
  }

  function onAskEvent(line) {
    var ev = null
    try { ev = JSON.parse(String(line || "")) } catch (e) { ev = null }
    if (!ev || !ev.event) return
    if (ev.event === "delta") {
      liveReply += String(ev.text || "")
      if (pendingAsk) pendingAsk.reply = liveReply
      boxThreadView.positionViewAtEnd()
    } else if (ev.event === "done") {
      if (pendingAsk) {
        pendingAsk.reply = String(ev.reply || liveReply)
        pendingAsk.pending = false
      }
      pendingAsk = null
      probe.refresh()
    } else if (ev.event === "error") {
      if (pendingAsk) {
        pendingAsk.reply = String(ev.message || "the ask failed")
        pendingAsk.failed = true
        pendingAsk.pending = false
      }
      pendingAsk = null
    }
  }

  // ---- update contract (State view) ----

  function updateState() {
    return updateCheck ? String(updateCheck.state || "unknown") : ""
  }

  function updateComponent() {
    if (updateCheck && Array.isArray(updateCheck.components)
        && updateCheck.components.length > 0)
      return updateCheck.components[0]
    return null
  }

  function updateGloss() {
    var comp = updateComponent()
    if (!comp) return "Not checked yet — Check grades this "
      + "build against the published repo."
    var cur = comp.current && comp.current.version
      ? String(comp.current.version) : "?"
    var up = comp.upstream && comp.upstream.version
      ? String(comp.upstream.version) : null
    switch (updateState()) {
      case "current": return "Up to date (" + cur + ")"
      case "available": return "Update available: " + cur
        + " → " + (up || "?")
      case "ahead": return "This build (" + cur + ") is ahead "
        + "of the published " + (up || "?")
        + " — nothing to install"
      default: return "Could not check — "
        + String(comp.reason || "no reason was given")
    }
  }

  function runUpdateCheck() {
    updateCheckProcess.command = [updateCheckPath]
    updateCheckProcess.running = true
  }

  function runUpdate() {
    updateBusy = true
    updateVerdict = ""
    updateProcess.command = [updatePath]
    updateProcess.running = true
  }

  // ---- docs seat ----

  function loadDocs() {
    docsProcess.command = [docsPath]
    docsProcess.running = true
  }

  function openDoc(name) {
    docsCurrent = name
    docReadProcess.command = [docsPath, name]
    docReadProcess.running = true
  }

  // ---- session lookup (State view) ----

  function lookupSession() {
    var uuid = sessionLookup.trim()
    if (uuid === "") return
    sessionProcess.command = [statePath, "session", uuid]
    sessionProcess.running = true
  }

  function saveSettingField(key, value) {
    settingProcess.command = [statePath, "set", key, value]
    settingProcess.running = true
  }

  // ---- verb processes ----

  Process {
    id: admitProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: { root.notice = ""; probe.refresh() }
    }
  }

  Process {
    id: closeProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: probe.refresh()
    }
  }

  Process {
    id: displayProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: probe.refresh()
    }
  }

  Process {
    id: receiptProcess
    running: false
    stdout: StdioCollector { waitForEnd: true }
  }

  Process {
    id: fleetActProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        if (out && out.ran && out.act === "install")
          root.notice = "install launched in a terminal — "
            + "the panel joins the fleet when it lands; "
            + "the switcher re-scans on the next probe"
        else if (out && out.ran && out.act === "update")
          root.notice = "update launched in a terminal — "
            + "that panel's own update verb is running"
        else if (out && out.ran && out.act === "admit") {
          root.notice = "admitted — the surface is displayed "
            + "in the Content seat"
          root.view = "content"
        } else if (out && out.ran && out.act === "open") {
          root.notice = "opened — the panel is displayed in "
            + "the Content seat"
          root.view = "content"
        }
        else if (out && out.offered === false)
          root.notice = String(out.reason || "no act offered")
        else if (out && out.error)
          root.notice = String(out.error)
        probe.refresh()
      }
    }
  }

  Process {
    id: captureProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.notice = out && out.file
          ? "capture landed: " + String(out.file)
          : (out && out.error ? "capture refused: "
             + String(out.error) : "capture done")
        probe.refresh()
      }
    }
  }

  Process {
    id: artifactsProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.artifacts = out && Array.isArray(out.artifacts)
          ? out.artifacts : []
      }
    }
  }

  Process {
    id: artifactReadProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        if (out && out.text !== undefined) {
          root.artifactName = String(out.name || "")
          root.artifactText = String(out.text)
          root.artifactNotice = out.truncated
            ? "shown truncated at 64 KB — export for the whole file"
            : ""
        } else {
          root.artifactNotice = out && out.error
            ? String(out.error) : "the artifact did not open"
        }
      }
    }
  }

  Process {
    id: artifactExportProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.artifactNotice = out && out.exportedTo
          ? "exported to " + String(out.exportedTo)
          : (out && out.error ? String(out.error)
             : "export finished")
        probe.refresh()
      }
    }
  }

  Process {
    id: askProcess
    running: false
    stdout: SplitParser {
      onRead: function (line) { root.onAskEvent(line) }
    }
    onRunningChanged: {
      if (!running && root.pendingAsk && !root.pendingAsk.failed
          && root.liveReply === "") {
        root.pendingAsk.reply = "the ask ended without an "
          + "answer — see the Tessera panel's serve log"
        root.pendingAsk.failed = true
        root.pendingAsk.pending = false
        root.pendingAsk = null
      }
    }
  }

  Process {
    id: updateCheckProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        if (out) root.updateCheck = out
      }
    }
  }

  Process {
    id: updateProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        root.updateBusy = false
        var lines = String(text || "").trim().split("\n")
        for (var i = lines.length - 1; i >= 0; i--)
          if (lines[i].indexOf("verdict:") === 0) {
            root.updateVerdict = lines[i]; break
          }
        if (root.updateVerdict === "")
          root.updateVerdict = "the update verb printed no verdict"
        probe.refresh()
      }
    }
  }

  Process {
    id: docsProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.docsList = out && Array.isArray(out.docs)
          ? out.docs : []
      }
    }
  }

  Process {
    id: docReadProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.docsText = out && out.text ? String(out.text) : ""
      }
    }
  }

  Process {
    id: sessionProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: function (text) {
        var out = null
        try { out = JSON.parse(String(text || "")) }
        catch (e) { out = null }
        root.sessionResult = out
      }
    }
  }

  Process {
    id: settingProcess
    running: false
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: probe.refresh()
    }
  }

  function displayInstance(id) {
    displayProcess.command = [statePath, "display", id]
    displayProcess.running = true
  }

  function cycleInstance(dir) {
    var open = probe.openInstances
    if (open.length < 2) return
    var idx = -1
    for (var i = 0; i < open.length; i++)
      if (open[i].instanceId === probe.displayedId) idx = i
    var next = open[(idx + dir + open.length) % open.length]
    displayInstance(String(next.instanceId))
  }

  // Ctrl+Alt+<position>: display the open instance at that
  // switcher position (container.showInstanceByIndex).
  function displayInstanceAt(pos) {
    var open = probe.openInstances
    if (pos < 0 || pos >= open.length) return
    displayInstance(String(open[pos].instanceId))
  }

  // Ctrl+Tab / Ctrl+Shift+Tab are container-delivered tab
  // cycling INSIDE the displayed surface (KB7): the container
  // forwards to the loaded content component when the
  // component offers a cycleTab hook; a component without
  // one has no tab seats to cycle and the chord is inert.
  function cycleContentTab(dir) {
    var item = contentLoader.item
    if (item && typeof item.cycleTab === "function")
      item.cycleTab(dir)
  }

  // F6: cycle focus across the container's three regions —
  // header, content, conversation box (container.cycleFocus).
  property int focusRegion: 0
  function cycleFocus() {
    focusRegion = (focusRegion + 1) % 3
    if (focusRegion === 0) keysButton.forceActiveFocus()
    else if (focusRegion === 1) {
      if (contentLoader.item
          && typeof contentLoader.item.forceActiveFocus
            === "function")
        contentLoader.item.forceActiveFocus()
      else keysButton.forceActiveFocus()
    } else boxInput.forceActiveFocus()
  }

  Connections {
    target: probe
    function onStatusChanged() { root.applySettings() }
  }

  // The global keymap, implemented as window-scoped chords —
  // the SOM-DOC-11058 map (KB7): keys.json declares the same
  // map as data for the popup, and the two are kept in step
  // (BUILD.md names the discipline). Instance switching and
  // the container verbs live in the Ctrl+Alt family (KB5);
  // Ctrl+Tab / Ctrl+Shift+Tab are container-delivered tab
  // cycling inside the displayed surface, forwarded to the
  // content component's cycleTab hook when it offers one.
  // Escape is the popup's dismiss and the focus release
  // (handled by the popup's closePolicy and the window's
  // Keys.onEscapePressed). Chords fire while the container
  // window holds focus; a Hyprland-level bind is the
  // operator's (CT23).
  Shortcut {
    sequence: "Ctrl+/"
    onActivated: keysPopup.open()
  }
  Shortcut {
    sequence: "Ctrl+Alt+Right"
    onActivated: root.cycleInstance(1)
  }
  Shortcut {
    sequence: "Ctrl+Alt+Left"
    onActivated: root.cycleInstance(-1)
  }
  Shortcut {
    sequence: "Ctrl+Tab"
    onActivated: root.cycleContentTab(1)
  }
  Shortcut {
    sequence: "Ctrl+Shift+Tab"
    onActivated: root.cycleContentTab(-1)
  }
  Shortcut {
    sequence: "Ctrl+Alt+C"
    onActivated: root.captureNow()
  }
  Shortcut {
    sequence: "Ctrl+Alt+D"
    onActivated: root.detachDisplayed()
  }
  Shortcut {
    sequence: "Ctrl+Alt+Shift+D"
    onActivated: root.duplicateDisplayed()
  }
  Shortcut {
    sequence: "Ctrl+Alt+W"
    onActivated: root.closeDisplayed()
  }
  Shortcut {
    sequence: "F6"
    onActivated: root.cycleFocus()
  }
  Shortcut {
    sequence: "Ctrl+Alt+Return"
    onActivated: boxInput.forceActiveFocus()
  }
  // Ctrl+Alt+1-9: the instance at that switcher position.
  Shortcut {
    sequence: "Ctrl+Alt+1"
    onActivated: root.displayInstanceAt(0)
  }
  Shortcut {
    sequence: "Ctrl+Alt+2"
    onActivated: root.displayInstanceAt(1)
  }
  Shortcut {
    sequence: "Ctrl+Alt+3"
    onActivated: root.displayInstanceAt(2)
  }
  Shortcut {
    sequence: "Ctrl+Alt+4"
    onActivated: root.displayInstanceAt(3)
  }
  Shortcut {
    sequence: "Ctrl+Alt+5"
    onActivated: root.displayInstanceAt(4)
  }
  Shortcut {
    sequence: "Ctrl+Alt+6"
    onActivated: root.displayInstanceAt(5)
  }
  Shortcut {
    sequence: "Ctrl+Alt+7"
    onActivated: root.displayInstanceAt(6)
  }
  Shortcut {
    sequence: "Ctrl+Alt+8"
    onActivated: root.displayInstanceAt(7)
  }
  Shortcut {
    sequence: "Ctrl+Alt+9"
    onActivated: root.displayInstanceAt(8)
  }
  // The seats in declared order (container.selectSeat):
  // Content, State, Fleet, Settings, Docs. Numbered chords
  // in the container's Ctrl+Alt family — Alt+<n> is the
  // panel tab grammar (KB8a) and stays the panels'.
  Shortcut {
    sequence: "Ctrl+Alt+Shift+1"
    onActivated: root.showSeat("content")
  }
  Shortcut {
    sequence: "Ctrl+Alt+Shift+2"
    onActivated: root.showSeat("state")
  }
  Shortcut {
    sequence: "Ctrl+Alt+Shift+3"
    onActivated: root.showSeat("fleet")
  }
  Shortcut {
    sequence: "Ctrl+Alt+Shift+4"
    onActivated: root.showSeat("settings")
  }
  Shortcut {
    sequence: "Ctrl+Alt+Shift+5"
    onActivated: root.showSeat("docs")
  }

  FloatingWindow {
    id: window
    title: "Container"
    color: Color.popups.background
    implicitWidth: Math.min(940,
      Screen.width > 0 ? Screen.width - 40 : 940)
    implicitHeight: Math.min(900,
      Screen.height > 0 ? Screen.height - 60 : 900)
    visible: false

    onVisibleChanged: {
      if (!visible && !root.closingFromHost) root.requestClose()
    }

    Rectangle {
      anchors.fill: parent
      color: Color.popups.background
      radius: Style.cornerRadius
      focus: true
      Keys.onEscapePressed: {
        // container.dismiss (KB7): Escape closes the popup;
        // otherwise it releases content focus back to the
        // header — it does not close the container.
        if (keysPopup.visible) keysPopup.close()
        else keysButton.forceActiveFocus()
      }

      ColumnLayout {
        anchors.fill: parent
        anchors.margins: Style.space(14)
        spacing: Style.space(8)

        // ---------- header (CT1-CT6) ----------
        // The header is the root column's first item and its
        // height is fixed by its controls: every text element
        // in it is single-line and height-capped (v0.3.2), and
        // the row itself carries a cap, so header text can
        // never inflate the row and push the seats and the
        // content out of the window (the device defect of
        // 2026-12-03 ~00:31 PT — see the note at the top of
        // this file).
        RowLayout {
          id: headerRow
          Layout.fillWidth: true
          Layout.maximumHeight: 64
          spacing: Style.space(8)

          // THE HEADER BUDGET (v0.5.1 — layout law, not a
          // hope). Every crew through v0.4.1 solved its own
          // slice of this row and the row as a whole still
          // over-subscribed: on the founder's box
          // (2026-12-03 ~01:05 PT) the strip's doubled
          // readings plus the identity line pushed Capture
          // through Keys off the window entirely. The
          // budget ends the negotiation: the allocation
          // order is FIXED — hex mark, switcher, the
          // SURFACE verbs (Capture/Detach/Duplicate, beside
          // the surface they act on), the strip, the
          // identity (elides), the CONTAINER verbs (Keys,
          // Close — never shed, always fully on-row). Every
          // element but the strip and the identity is sized
          // by its content and cannot be squeezed; the
          // strip's width is BOUND to what remains after
          // the never-shed allocations are reserved at
          // their maximums and the identity at its floor,
          // so by construction the row cannot overflow:
          // the strip clips internally at its bound, the
          // identity elides at its floor, and the verbs are
          // on the row at every width ≥1024. The strip also
          // keeps its 560 content cap — a wide window grows
          // the identity, not the strip.
          readonly property int stripBudget: Math.max(
            0, Math.min(560, width
              - (22 + 300 + surfaceVerbs.implicitWidth + 96
                 + containerVerbs.implicitWidth
                 + 8 * Style.space(8))))

          Canvas {
            id: hexMark
            width: 22
            height: 22
            property bool live: root.displayed !== null
            onLiveChanged: requestPaint()
            onPaint: {
              var ctx = getContext("2d")
              ctx.reset()
              var w = width, h = height, cx = w / 2, cy = h / 2
              var r = Math.min(w, h) / 2 - 1
              ctx.beginPath()
              for (var i = 0; i < 6; i++) {
                var a = Math.PI / 3 * i - Math.PI / 2
                var x = cx + r * Math.cos(a), y = cy + r * Math.sin(a)
                if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y)
              }
              ctx.closePath()
              ctx.lineWidth = 2
              ctx.strokeStyle = live ? "#C9A227"
                : Qt.darker(Color.foreground, 1.4)
              ctx.stroke()
            }
          }

          Button {
            id: switcher
            // The hand-rolled switcher (v0.4.1): a toggle
            // button over the in-layout list below the seat
            // row (id: switcherList). It replaced a ComboBox
            // whose popup is a separate surface with geometry
            // the shell derives from layout state — on the
            // founder's box that popup rendered as a giant
            // empty rectangle over the panel, and the rig
            // reproduced the class offscreen (a ComboBox
            // popup ballooning off a hidden seat's degenerate
            // geometry). No popup exists in this switcher
            // now, so the class cannot recur here. The
            // button's floor keeps it from being squeezed
            // below readability by an over-subscribed header.
            Layout.preferredWidth: 300
            Layout.minimumWidth: 240
            Layout.maximumWidth: 300
            text: (root.switcherIndex >= 0
                   ? root.switcherLabels[root.switcherIndex]
                   : "surfaces")
              + (root.switcherOpen ? "  ▴" : "  ▾")
            onClicked: root.switcherOpen = !root.switcherOpen
          }

          // The SURFACE verbs (v0.5.1 placement, per the
          // budget's fixed order and the chrome spec's VP
          // law): Capture/Detach/Duplicate act on the
          // displayed surface, so they sit beside the
          // switcher — never in the window-controls row,
          // where the founder found Capture "in a weird
          // spot". The group is content-sized and rigid:
          // a verb is never shed and never squeezed.
          RowLayout {
            id: surfaceVerbs
            Layout.minimumWidth: implicitWidth
            Layout.preferredWidth: implicitWidth
            Layout.maximumWidth: implicitWidth
            spacing: Style.space(8)

            Button {
              Layout.minimumWidth: implicitWidth
              text: "Capture"
              enabled: root.displayed !== null
                && (root.displayed.capabilities || [])
                     .indexOf("capture") >= 0
              onClicked: root.captureNow()
            }
            Button {
              Layout.minimumWidth: implicitWidth
              text: "Detach"
              enabled: root.displayed !== null
                && (root.displayed.capabilities || [])
                     .indexOf("detach") >= 0
              onClicked: root.detachDisplayed()
            }
            Button {
              Layout.minimumWidth: implicitWidth
              text: "Duplicate"
              enabled: root.displayed !== null
                && (root.displayed.capabilities || [])
                     .indexOf("duplicate") >= 0
              onClicked: root.duplicateDisplayed()
            }
          }

          RowLayout {
            id: widgetStrip
            // The strip is the header's ONE flexible
            // region, and since v0.5.1 its width is the
            // budget (headerRow.stripBudget): bound as
            // preferred AND maximum, floored at zero, so
            // the strip takes exactly the width the
            // never-shed allocations leave — no more, at
            // any window width. Inside, the chips keep
            // their own caps (v0.3.2) and their minimums
            // are zeroed, so the strip's content can never
            // hold the row hostage from inside either:
            // what exceeds the bound clips at the strip's
            // edge (clip below), the same degrade-by-clip
            // discipline, now with the arithmetic closed.
            Layout.minimumWidth: 0
            Layout.preferredWidth: headerRow.stripBudget
            Layout.maximumWidth: headerRow.stripBudget
            clip: true
            spacing: Style.space(12)
            visible: root.stripChips.length > 0
              || root.stripWidgetFiles.length > 0

            Repeater {
              model: root.stripChips
              delegate: RowLayout {
                spacing: Style.space(4)

                Canvas {
                  width: 46
                  height: 14
                  visible: modelData.type === "series"
                  property var pts: modelData.points || []
                  onPtsChanged: requestPaint()
                  Component.onCompleted: requestPaint()
                  onPaint: {
                    var ctx = getContext("2d")
                    ctx.reset()
                    if (pts.length < 2) return
                    var max = 1
                    for (var i = 0; i < pts.length; i++)
                      if (pts[i] > max) max = pts[i]
                    ctx.beginPath()
                    for (var j = 0; j < pts.length; j++) {
                      var x = j * (width - 2)
                        / (pts.length - 1) + 1
                      var y = height - 2
                        - (pts[j] / max) * (height - 4)
                      if (j === 0) ctx.moveTo(x, y)
                      else ctx.lineTo(x, y)
                    }
                    ctx.lineWidth = 1.5
                    ctx.strokeStyle = root.widgetColor(
                      modelData.grade)
                    ctx.stroke()
                  }
                }
                TextEdit {
                  // A chip's value: sized to content, capped
                  // (v0.3.2). NoWrap + clip + the caps are
                  // what keep the strip from ever again
                  // taking the header's width hostage — a
                  // long reading clips at its cap instead of
                  // squeezing a sibling.
                  Layout.minimumWidth: 0
                  Layout.maximumWidth: 150
                  Layout.maximumHeight: 26
                  clip: true
                  text: modelData.type === "state"
                    && modelData.short
                    ? modelData.short : modelData.text
                  readOnly: true
                  selectByMouse: true
                  wrapMode: TextEdit.NoWrap
                  font.bold: true
                  font.pixelSize: Style.font.body
                  color: root.widgetColor(modelData.grade)
                }
                TextEdit {
                  // A chip's gloss: the same discipline.
                  Layout.minimumWidth: 0
                  Layout.maximumWidth: 170
                  Layout.maximumHeight: 24
                  clip: true
                  text: modelData.gloss
                  readOnly: true
                  selectByMouse: true
                  wrapMode: TextEdit.NoWrap
                  font.pixelSize: Style.font.caption
                  color: Qt.darker(Color.foreground, 1.6)
                }
              }
            }

            // The file-form chips (§11 W10): each hosted
            // by WidgetFile under the same caps as a
            // reading chip — the file's face or its error,
            // one line, never a geometry surprise.
            Repeater {
              model: root.stripWidgetFiles
              delegate: WidgetFile {
                Layout.minimumWidth: 0
                Layout.maximumWidth: 340
                Layout.maximumHeight: 26
                clip: true
                filePath: String(modelData.path || "")
                fileUrl: String(modelData.url || "")
                missing: !!modelData.missing
                center: root.widgetCenter
              }
            }
          }

          // The identity's elision (v0.5.1): the metrics
          // shorten the text to the line's actual width
          // with an ellipsis, so the identity ELIDES —
          // it can no longer be clipped mid-glyph at the
          // row's edge (the founder's renders, twice).
          // The full session string stays on the State
          // seat, whole and selectable.
          TextMetrics {
            id: identityMetrics
            font: identityLine.font
            elide: Text.ElideRight
            elideWidth: Math.max(0, identityLine.width)
            text: root.displayed
              ? root.displayedPanelId + "  ·  session "
                + root.displayedSession
              : "no instance displayed — pick a surface in the switcher to admit it"
          }

          TextEdit {
            id: identityLine
            // The header's second flexible element, and
            // its junior one (the budget's order): fillWidth
            // absorbs the row's slack after the strip has
            // taken its bound, and the floor is now an
            // ELISION floor — at 96 the line still names
            // the surface and the session's head before
            // the ellipsis. NoWrap + the one-line height
            // cap stand from v0.3.2 (no wrap-into-a-column,
            // ever), and the text itself is the metrics'
            // elided form, so the tail is an ellipsis
            // inside the line, never a glyph cut by the
            // window's edge.
            Layout.fillWidth: true
            Layout.minimumWidth: 96
            Layout.maximumHeight: 24
            clip: true
            text: identityMetrics.elidedText
            readOnly: true
            selectByMouse: true
            color: Color.foreground
            font.pixelSize: Style.font.caption
            wrapMode: TextEdit.NoWrap
          }

          // The CONTAINER verbs (v0.5.1 placement): Keys
          // and Close are the window's own furniture, so
          // they close the row — Close last — content-sized
          // and rigid like the surface verbs. These are
          // the budget's never-shed tail: the strip's bound
          // already reserved their full width, so they are
          // on the row at every width, unconditionally.
          RowLayout {
            id: containerVerbs
            Layout.minimumWidth: implicitWidth
            Layout.preferredWidth: implicitWidth
            Layout.maximumWidth: implicitWidth
            spacing: Style.space(8)

            Button {
              id: keysButton
              Layout.minimumWidth: implicitWidth
              text: "Keys"
              onClicked: keysPopup.open()
            }
            Button {
              Layout.minimumWidth: implicitWidth
              text: "Close"
              enabled: root.displayed !== null
              onClicked: root.closeDisplayed()
            }
          }
        }

        RowLayout {
          id: seatRow
          Layout.fillWidth: true
          spacing: Style.space(8)

          Button {
              Layout.minimumWidth: implicitWidth
            text: "Content"
            highlighted: root.view === "content"
            onClicked: root.showSeat("content")
          }
          Button {
              Layout.minimumWidth: implicitWidth
            text: "State"
            highlighted: root.view === "state"
            onClicked: root.showSeat("state")
          }
          Button {
              Layout.minimumWidth: implicitWidth
            text: "Fleet"
            highlighted: root.view === "fleet"
            onClicked: root.showSeat("fleet")
          }
          Button {
              Layout.minimumWidth: implicitWidth
            text: "Settings"
            highlighted: root.view === "settings"
            onClicked: root.showSeat("settings")
          }
          Button {
              Layout.minimumWidth: implicitWidth
            text: "Docs"
            highlighted: root.view === "docs"
            onClicked: root.showSeat("docs")
          }
          TextEdit {
            // The notice is the seat row's flexible element,
            // and it is height-capped (v0.4.1): a long notice
            // wraps to at most two lines and clips, so the
            // seat row's height is bounded like the header's
            // — the row can never again grow and push the
            // seats' own content out of the window.
            Layout.fillWidth: true
            Layout.maximumHeight: 40
            clip: true
            text: root.notice
            visible: root.notice !== ""
            readOnly: true
            selectByMouse: true
            color: Color.accent
            font.pixelSize: Style.font.caption
            wrapMode: TextEdit.Wrap
          }
        }

        // ---------- the switcher list (v0.4.1) ----------
        // The switcher's targets, in the layout: one row
        // per target in the Fleet board's own pattern — a
        // selectable label and its act as a button. The
        // region is height-capped and scrolls internally;
        // it opens and closes with the header's toggle
        // button and closes on any pick. There is no popup
        // anywhere in this switcher: a popup is a separate
        // surface whose geometry the shell derives from
        // layout state, which is exactly what rendered as
        // the giant empty rectangle on the founder's box.
        Flickable {
          id: switcherList
          Layout.fillWidth: true
          Layout.preferredHeight: Math.min(
            switcherCol.implicitHeight, 264)
          Layout.maximumHeight: 264
          visible: root.switcherOpen
            && root.switcherTargets.length > 0
          contentWidth: width
          contentHeight: switcherCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: switcherCol
            // Exactly the list's width, bound by id —
            // the same narrow-width discipline as the
            // Fleet board's column (v0.5.1): rows wrap
            // inside the list at 1280 and 1024 instead
            // of overflowing it.
            width: switcherList.width
            spacing: Style.space(2)

            Repeater {
              model: root.switcherTargets
              delegate: RowLayout {
                Layout.fillWidth: true
                spacing: Style.space(8)
                TextEdit {
                  Layout.fillWidth: true
                  text: modelData.label
                  readOnly: true
                  selectByMouse: true
                  color: modelData.grey
                    ? Qt.darker(Color.foreground, 1.8)
                    : Color.foreground
                  font.pixelSize: Style.font.body
                  wrapMode: TextEdit.Wrap
                }
                Button {
                  Layout.minimumWidth: implicitWidth
                  text: String(modelData.act || "")
                  visible: !!modelData.act
                  onClicked: root.switcherPicked(index)
                }
              }
            }
          }
        }

        // ---------- content view ----------
        ColumnLayout {
          Layout.fillWidth: true
          Layout.fillHeight: true
          visible: root.view === "content"
          spacing: Style.space(8)

          TextEdit {
            Layout.fillWidth: true
            visible: root.displayed === null
            text: "Nothing is contained yet. Surfaces that "
              + "declare a container section in their "
              + "registration appear in the switcher; picking "
              + "one admits it — the container checks the "
              + "registration, enforces the declared capability "
              + "ceiling, and mints the session UUID. Panels "
              + "without a container section are listed in the "
              + "State view with their reason."
            readOnly: true
            selectByMouse: true
            color: Color.foreground
            font.pixelSize: Style.font.body
            wrapMode: TextEdit.Wrap
          }

          TextEdit {
            Layout.fillWidth: true
            visible: root.contentError !== ""
            text: root.contentError
            readOnly: true
            selectByMouse: true
            color: "#c0392b"
            font.pixelSize: Style.font.body
            wrapMode: TextEdit.Wrap
          }

          Loader {
            id: contentLoader
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: root.displayed !== null
            onLoaded: root.onContentLoaded()
            onStatusChanged: {
              if (status === Loader.Error)
                root.contentError = "the content component for "
                  + (root.displayedSurface
                     ? String(root.displayedSurface.surface)
                     : "the displayed surface")
                  + " did not load — the component file is "
                  + (root.displayedSurface
                     ? String(root.displayedSurface.contentPath)
                     : "?")
            }
          }

          // The artifact door (CT29-CT32).
          ColumnLayout {
            Layout.fillWidth: true
            visible: root.displayed !== null
              && (root.displayed.capabilities || [])
                   .indexOf("artifacts") >= 0
            spacing: Style.space(4)

            TextEdit {
              Layout.fillWidth: true
              text: "Artifacts — "
                + (root.displayedSurface
                   ? String(root.displayedSurface.displayName
                            || root.displayedSurface.surface)
                   : "")
                + " (declared by the surface; the container "
                + "invents no access)"
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            ListView {
              Layout.fillWidth: true
              Layout.preferredHeight: 96
              clip: true
              model: root.artifacts
              delegate: RowLayout {
                width: ListView.view.width
                spacing: Style.space(8)
                TextEdit {
                  Layout.fillWidth: true
                  text: String(modelData.label || "") + " · "
                    + String(modelData.name || "") + " · "
                    + String(modelData.size || 0) + " B"
                  readOnly: true
                  selectByMouse: true
                  color: Color.foreground
                  font.pixelSize: Style.font.caption
                  wrapMode: TextEdit.Wrap
                }
                Button {
                  text: "Open"
                  onClicked: root.openArtifact(
                    String(modelData.name))
                }
                Button {
                  text: "Export"
                  onClicked: root.exportArtifact(
                    String(modelData.name))
                }
              }
            }

            TextEdit {
              Layout.fillWidth: true
              visible: root.artifactNotice !== ""
              text: root.artifactNotice
              readOnly: true
              selectByMouse: true
              color: Color.accent
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Flickable {
              Layout.fillWidth: true
              Layout.preferredHeight: 130
              visible: root.artifactText !== ""
              contentWidth: width
              contentHeight: artifactView.implicitHeight
              clip: true
              ScrollBar.vertical: ScrollBar {
                policy: ScrollBar.AsNeeded
              }
              TextEdit {
                id: artifactView
                width: parent.width
                text: root.artifactText
                readOnly: true
                selectByMouse: true
                color: Color.foreground
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }
          }
        }

        // ---------- state view ----------
        Flickable {
          Layout.fillWidth: true
          Layout.fillHeight: true
          visible: root.view === "state"
          contentWidth: width
          contentHeight: stateCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: stateCol
            width: parent.width
            spacing: Style.space(10)

            TextEdit {
              Layout.fillWidth: true
              text: "Container — somacomarchy.container "
                + (probe.status && probe.status.plugin
                   ? String(probe.status.plugin.version || "")
                   : "")
                + " · " + root.pluginDir
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.body
              wrapMode: TextEdit.Wrap
            }

            TextEdit {
              Layout.fillWidth: true
              text: root.updateGloss()
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.body
              wrapMode: TextEdit.Wrap
            }

            RowLayout {
              spacing: Style.space(8)
              Button {
                text: "Check"
                onClicked: root.runUpdateCheck()
              }
              Button {
                text: "Update"
                enabled: !root.updateBusy
                  && root.updateState() === "available"
                onClicked: root.runUpdate()
              }
              TextEdit {
                Layout.fillWidth: true
                text: root.updateVerdict
                visible: root.updateVerdict !== ""
                readOnly: true
                selectByMouse: true
                color: Color.accent
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }

            TextEdit {
              Layout.fillWidth: true
              text: "Instances — the switcher's truth. A session "
                + "UUID is minted at admission and rides every "
                + "receipt the session produces."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.instances
              delegate: RowLayout {
                Layout.fillWidth: true
                spacing: Style.space(8)
                TextEdit {
                  Layout.fillWidth: true
                  text: String(modelData.displayName
                               || modelData.surface)
                    + " · " + String(modelData.panelId || "")
                    + " · session "
                    + String(modelData.sessionUuid || "")
                    + " · " + String(modelData.state || "")
                  readOnly: true
                  selectByMouse: true
                  color: Color.foreground
                  font.pixelSize: Style.font.caption
                  wrapMode: TextEdit.Wrap
                }
                Button {
                  text: "Display"
                  visible: modelData.state === "open"
                    && modelData.instanceId !== probe.displayedId
                  onClicked: root.displayInstance(
                    String(modelData.instanceId))
                }
              }
            }

            TextEdit {
              Layout.fillWidth: true
              text: "Fleet — every panel in the index, "
                + "graded against this box. The Fleet seat "
                + "renders these same rows as the God's View "
                + "board, each with its act on its row."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.fleet
              delegate: TextEdit {
                Layout.fillWidth: true
                text: String(modelData.name || modelData.panelId
                             || "")
                  + " · " + String(modelData.state || "")
                  + (modelData.installedVersion
                     ? " · installed "
                       + String(modelData.installedVersion)
                     : "")
                  + (modelData.indexVersion
                     ? " · index "
                       + String(modelData.indexVersion)
                     : "")
                  + (modelData.reason
                     ? " — " + String(modelData.reason) : "")
                readOnly: true
                selectByMouse: true
                color: (modelData.state
                        === "installed-unregistered"
                        || modelData.state === "not-installed"
                        || modelData.state === "package-route")
                  ? Qt.darker(Color.foreground, 1.6)
                  : Color.foreground
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }

            TextEdit {
              Layout.fillWidth: true
              visible: probe.refusals.length > 0
              text: "Admission refusals (receipted, never silent):"
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.refusals
              delegate: TextEdit {
                Layout.fillWidth: true
                text: String(modelData.summary || "")
                readOnly: true
                selectByMouse: true
                color: "#c0392b"
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }

            TextEdit {
              Layout.fillWidth: true
              text: "Recent records — every act below carries "
                + "its session UUID in the log; read one back "
                + "with the session lookup."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.recent
              delegate: TextEdit {
                Layout.fillWidth: true
                text: "#" + String(modelData.seq || "")
                  + " " + String(modelData.act || "") + " — "
                  + String(modelData.summary || "")
                  + (modelData.sessionUuid
                     ? " · session "
                       + String(modelData.sessionUuid)
                           .substring(0, 8)
                     : "")
                readOnly: true
                selectByMouse: true
                color: Color.foreground
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }

            RowLayout {
              Layout.fillWidth: true
              spacing: Style.space(8)
              TextField {
                id: sessionField
                Layout.fillWidth: true
                placeholderText: "session UUID — read its timeline"
                text: root.sessionLookup
                onTextEdited: root.sessionLookup = text
                onAccepted: root.lookupSession()
              }
              Button {
                text: "Read timeline"
                onClicked: root.lookupSession()
              }
            }

            TextEdit {
              Layout.fillWidth: true
              visible: root.sessionResult !== null
              text: root.sessionResult
                ? (root.sessionResult.found
                   ? "session " + root.sessionLookup + " — "
                     + String(root.sessionResult.count)
                     + " receipted acts. The timeline covers "
                     + "receipted acts through verbs; it is not "
                     + "a screen recording."
                   : "no records under session "
                     + root.sessionLookup)
                : ""
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: root.sessionResult
                && Array.isArray(root.sessionResult.events)
                ? root.sessionResult.events : []
              delegate: TextEdit {
                Layout.fillWidth: true
                text: String(modelData.ts || "") + "  "
                  + String(modelData.act || "") + " — "
                  + String(modelData.summary || "")
                readOnly: true
                selectByMouse: true
                color: Color.foreground
                font.pixelSize: Style.font.caption
                wrapMode: TextEdit.Wrap
              }
            }

          }
        }

        // ---------- fleet view (the God's View board) ----------
        Flickable {
          id: fleetBoard
          Layout.fillWidth: true
          Layout.fillHeight: true
          visible: root.view === "fleet"
          contentWidth: width
          contentHeight: fleetCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: fleetCol
            // The column is exactly the board's width —
            // bound to the Flickable by id (v0.5.1), so
            // its wrapping text and its rows wrap INSIDE
            // the board at every window width instead of
            // overflowing horizontally (the v0.4.1
            // remainder: at 1280 the rows' act buttons sat
            // past the window's edge and the intro text
            // wrapped at its unwrapped width).
            width: fleetBoard.width
            spacing: Style.space(10)

            TextEdit {
              Layout.fillWidth: true
              text: "Fleet — God's View: every panel in the "
                + "index, graded against this box. Each row "
                + "carries its state, its version pair where "
                + "known, and its act as a button — the "
                + "button is the tap, and the act rides "
                + "bin/container-fleet act, receipted. A row "
                + "with no act states why not. The board "
                + "refreshes when shown and after an act "
                + "returns."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.body
              wrapMode: TextEdit.Wrap
            }

            TextEdit {
              Layout.fillWidth: true
              visible: !!(probe.fleetIndex
                          && probe.fleetIndex.stale)
              text: probe.fleetIndex
                ? "Index — STALE: these rows grade against "
                  + (probe.fleetIndex.source === "cache"
                     ? "the cached index from "
                       + String(probe.fleetIndex.fetchedAt
                                || "an earlier fetch")
                     : "the shipped snapshot in this tree")
                  + (probe.fleetIndex.reason
                     ? " (" + String(probe.fleetIndex.reason)
                       + ")"
                     : "")
                  + ". Versions may understate what the "
                  + "index repo now serves."
                : ""
              readOnly: true
              selectByMouse: true
              color: Color.accent
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            TextEdit {
              Layout.fillWidth: true
              visible: probe.fleet.length === 0
              text: "No fleet rows yet — the probe has not "
                + "landed, or the index and the plugins dir "
                + "are both empty on this box."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.fleet
              delegate: RowLayout {
                Layout.fillWidth: true
                spacing: Style.space(8)

                TextEdit {
                  Layout.fillWidth: true
                  text: String(modelData.name
                               || modelData.panelId || "")
                    + " · " + String(modelData.state || "")
                    + (modelData.installedVersion
                       ? " · installed "
                         + String(modelData.installedVersion)
                       : "")
                    + (modelData.indexVersion
                       ? " · index "
                         + String(modelData.indexVersion)
                       : "")
                    + (modelData.action
                       && modelData.action.whyNot
                       ? " — "
                         + String(modelData.action.whyNot)
                       : (modelData.reason
                          && modelData.action
                          && modelData.action.kind
                          ? " — " + String(modelData.reason)
                          : ""))
                  readOnly: true
                  selectByMouse: true
                  color: (modelData.state
                          === "installed-unregistered"
                          || modelData.state === "not-installed"
                          || modelData.state
                            === "package-route")
                    ? Qt.darker(Color.foreground, 1.6)
                    : Color.foreground
                  font.pixelSize: Style.font.caption
                  wrapMode: TextEdit.Wrap
                }
                Button {
                  text: modelData.action
                    ? String(modelData.action.label || "")
                    : ""
                  visible: !!(modelData.action
                              && modelData.action.kind)
                  onClicked: root.fleetRowAct(modelData)
                }
              }
            }
          }
        }

        // ---------- settings view ----------
        Flickable {
          Layout.fillWidth: true
          Layout.fillHeight: true
          visible: root.view === "settings"
          contentWidth: width
          contentHeight: settingsCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: settingsCol
            width: parent.width
            spacing: Style.space(10)

            TextEdit {
              Layout.fillWidth: true
              text: "Settings — panel controls, persisted by "
                + "the panel itself."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            RowLayout {
              spacing: Style.space(8)
              TextEdit {
                text: "Capture kind"
                readOnly: true
                selectByMouse: true
                color: Color.foreground
                font.pixelSize: Style.font.caption
              }
              RowLayout {
                // The capture-kind picker (v0.4.1): five
                // toggle buttons in the seat grammar —
                // highlighted is the current kind — where a
                // ComboBox stood. It was the panel's second
                // ComboBox, and the rig's before-render caught
                // its popup ballooning into a giant blank
                // rectangle off this hidden seat's geometry:
                // the same class as the switcher's, removed
                // the same way. No ComboBox remains in this
                // panel.
                spacing: Style.space(4)
                Repeater {
                  model: ["fullscreen", "region", "windows",
                          "smart", "scroll"]
                  delegate: Button {
                    Layout.minimumWidth: implicitWidth
                    text: modelData
                    highlighted: (probe.settings
                      ? String(probe.settings.captureKind
                               || "fullscreen")
                      : "fullscreen") === modelData
                    onClicked: root.saveSettingField(
                      "captureKind", modelData)
                  }
                }
              }
            }

            RowLayout {
              Layout.fillWidth: true
              spacing: Style.space(8)
              TextField {
                Layout.fillWidth: true
                placeholderText: "capture folder (blank = Pictures/Captures)"
                text: root.captureDirField
                onTextEdited: root.captureDirField = text
              }
              Button {
                text: "Save"
                onClicked: root.saveSettingField("captureDir",
                                                 root.captureDirField)
              }
            }

            RowLayout {
              Layout.fillWidth: true
              spacing: Style.space(8)
              TextField {
                Layout.fillWidth: true
                placeholderText: "export folder (blank = Documents)"
                text: root.exportDirField
                onTextEdited: root.exportDirField = text
              }
              Button {
                text: "Save"
                onClicked: root.saveSettingField("exportDir",
                                                  root.exportDirField)
              }
            }

          }
        }

        // ---------- docs view ----------
        Flickable {
          Layout.fillWidth: true
          Layout.fillHeight: true
          visible: root.view === "docs"
          contentWidth: width
          contentHeight: docsCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: docsCol
            width: parent.width
            spacing: Style.space(10)

            TextEdit {
              Layout.fillWidth: true
              text: "Docs — the files this tree ships."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            RowLayout {
              spacing: Style.space(8)
              Repeater {
                model: root.docsList
                delegate: Button {
                  text: String(modelData.name || "")
                  onClicked: root.openDoc(String(modelData.name))
                }
              }
            }

            TextEdit {
              Layout.fillWidth: true
              visible: root.docsText !== ""
              text: root.docsText
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }
          }
        }

        // ---------- the conversation box (CT25) ----------
        ColumnLayout {
          Layout.fillWidth: true
          spacing: Style.space(4)

          TextEdit {
            Layout.fillWidth: true
            text: root.displayed
              ? "Conversation — bound to " + root.displayedPanelId
                + " · session " + root.sessionShort
                + (probe.server && probe.server.up
                   ? " · serving"
                     + (probe.server.models
                        && probe.server.models.length > 0
                        ? " " + String(probe.server.models[0])
                        : "")
                   : " · the Tessera server is not answering")
              : "Conversation — no instance displayed; the box "
                + "binds when an instance is."
            readOnly: true
            selectByMouse: true
            color: Color.foreground
            font.pixelSize: Style.font.caption
            wrapMode: TextEdit.Wrap
          }

          ListView {
            id: boxThreadView
            Layout.fillWidth: true
            Layout.preferredHeight: 170
            clip: true
            model: root.boxThread
            delegate: ColumnLayout {
              width: ListView.view.width
              spacing: Style.space(2)
              TextEdit {
                Layout.fillWidth: true
                text: "you — " + String(modelData.prompt || "")
                readOnly: true
                selectByMouse: true
                color: Color.accent
                font.pixelSize: Style.font.body
                wrapMode: TextEdit.Wrap
              }
              TextEdit {
                Layout.fillWidth: true
                text: modelData.pending
                    && String(modelData.reply || "") === ""
                  ? "asking… " + root.askElapsed + "s"
                  : String(modelData.reply || "")
                readOnly: true
                selectByMouse: true
                color: modelData.failed ? "#c0392b"
                  : Color.foreground
                font.pixelSize: Style.font.body
                wrapMode: TextEdit.Wrap
              }
            }
          }

          RowLayout {
            Layout.fillWidth: true
            spacing: Style.space(8)
            TextField {
              id: boxInput
              Layout.fillWidth: true
              placeholderText: root.displayed
                ? "ask — the turn is addressed to the displayed surface"
                : "admit a surface first"
              enabled: root.displayed !== null
              onAccepted: root.askNow()
            }
            Button {
              text: "Ask"
              enabled: root.displayed !== null
                && root.pendingAsk === null
              onClicked: root.askNow()
            }
          }
        }
      }

      // ---------- the shortcuts popup ----------
      Popup {
        id: keysPopup
        anchors.centerIn: parent
        width: 580
        height: Math.min(640, window.height - 80)
        modal: false
        focus: true
        closePolicy: Popup.CloseOnEscape
          | Popup.CloseOnPressOutside

        background: Rectangle {
          color: Color.popups.background
          radius: Style.cornerRadius
          border.color: Qt.darker(Color.foreground, 1.6)
        }

        contentItem: Flickable {
          contentWidth: width
          contentHeight: keysCol.implicitHeight
          clip: true
          ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
          }

          ColumnLayout {
            id: keysCol
            width: parent.width
            spacing: Style.space(6)

            TextEdit {
              Layout.fillWidth: true
              text: "Keyboard shortcuts"
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.body
              wrapMode: TextEdit.Wrap
            }

            TextEdit {
              Layout.fillWidth: true
              text: "Global — the container's map, in force in "
                + "every instance (keys.json: the SOM-DOC-11058 "
                + "global map, declared as data)."
              readOnly: true
              selectByMouse: true
              color: Color.accent
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: probe.status && probe.status.keys
                ? probe.status.keys.global : []
              delegate: RowLayout {
                Layout.fillWidth: true
                spacing: Style.space(10)
                TextEdit {
                  Layout.preferredWidth: 130
                  text: String(modelData.key || "")
                  readOnly: true
                  selectByMouse: true
                  color: Color.foreground
                  font.pixelSize: Style.font.caption
                  wrapMode: TextEdit.Wrap
                }
                ColumnLayout {
                  Layout.fillWidth: true
                  spacing: 0
                  TextEdit {
                    Layout.fillWidth: true
                    text: String(modelData.gloss || "")
                    readOnly: true
                    selectByMouse: true
                    color: Color.foreground
                    font.pixelSize: Style.font.caption
                    wrapMode: TextEdit.Wrap
                  }
                  TextEdit {
                    Layout.fillWidth: true
                    visible: !!modelData.context
                      || !!modelData.shadows
                    text: (modelData.context
                           ? "holds: " + String(modelData.context)
                           : "")
                      + (modelData.context && modelData.shadows
                         ? " · " : "")
                      + (modelData.shadows
                         ? "shadows " + String(modelData.shadows)
                           + " (KB6)" : "")
                    readOnly: true
                    selectByMouse: true
                    color: Color.accent
                    font.pixelSize: Style.font.caption
                    wrapMode: TextEdit.Wrap
                  }
                }
              }
            }

            TextEdit {
              Layout.fillWidth: true
              text: root.displayedSurface
                ? "Panel — "
                  + String(root.displayedSurface.displayName
                           || root.displayedSurface.surface)
                  + ", the displayed instance's own map "
                  + "(declared in its registration)."
                : "Panel — no instance is displayed."
              readOnly: true
              selectByMouse: true
              color: Color.accent
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            TextEdit {
              Layout.fillWidth: true
              visible: (!root.displayedSurface
                || !root.displayedSurface.keys
                || root.displayedSurface.keys.length === 0)
                && !(root.displayedSurface
                     && root.displayedSurface.keysProblems
                     && root.displayedSurface.keysProblems.length
                       > 0)
              text: root.displayedSurface
                ? "This panel declares no keys of its own — "
                  + "the global map above is the whole map here."
                : "Admit a surface and its declared keys, if "
                  + "it declares any, appear here."
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }

            Repeater {
              model: root.displayedSurface
                && root.displayedSurface.keys
                ? root.displayedSurface.keys : []
              delegate: RowLayout {
                Layout.fillWidth: true
                spacing: Style.space(10)
                TextEdit {
                  Layout.preferredWidth: 130
                  text: String(modelData.key || "")
                  readOnly: true
                  selectByMouse: true
                  color: Color.foreground
                  font.pixelSize: Style.font.caption
                  wrapMode: TextEdit.Wrap
                }
                ColumnLayout {
                  Layout.fillWidth: true
                  spacing: 0
                  TextEdit {
                    Layout.fillWidth: true
                    text: String(modelData.gloss || "")
                    readOnly: true
                    selectByMouse: true
                    color: Color.foreground
                    font.pixelSize: Style.font.caption
                    wrapMode: TextEdit.Wrap
                  }
                  TextEdit {
                    Layout.fillWidth: true
                    visible: !!modelData.context
                      || !!modelData.shadows
                    text: (modelData.context
                           ? "holds: " + String(modelData.context)
                           : "")
                      + (modelData.context && modelData.shadows
                         ? " · " : "")
                      + (modelData.shadows
                         ? "shadows " + String(modelData.shadows)
                           + " (KB6)" : "")
                    readOnly: true
                    selectByMouse: true
                    color: Color.accent
                    font.pixelSize: Style.font.caption
                    wrapMode: TextEdit.Wrap
                  }
                }
              }
            }

            TextEdit {
              Layout.fillWidth: true
              visible: !!root.displayedSurface
                && !!root.displayedSurface.keysProblems
                && root.displayedSurface.keysProblems.length > 0
              text: "Declaration problems in this panel's map — "
                + "stated here, never fatal; the readable rows "
                + "above still apply:\n"
                + (root.displayedSurface
                   && root.displayedSurface.keysProblems
                   ? root.displayedSurface.keysProblems.join("\n")
                   : "")
              readOnly: true
              selectByMouse: true
              color: Color.foreground
              font.pixelSize: Style.font.caption
              wrapMode: TextEdit.Wrap
            }
          }
        }
      }
    }
  }
}
