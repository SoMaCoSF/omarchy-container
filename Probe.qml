import QtQuick
import Quickshell.Io

// Shared state probe for somacomarchy.container.
//
// Runs bin/container-probe on an interval and parses its single
// JSON status object: the admissible surfaces, the open
// instances and which is displayed, the settings, the record
// log's recent acts, and the conversation surface's merged
// server/thread state for the docked box. The QML never
// invents state — a field the probe could not read stays null
// and the surface says so.
//
// Path seam (UNVERIFIED in the real shell, the fleet's standing
// note): the script path is derived from this file's own URL
// via Qt.resolvedUrl, standard Quickshell behavior.
Item {
  id: root
  visible: false

  property int intervalSec: 15

  property var status: null
  property string error: ""

  readonly property string pluginDir: {
    var url = String(Qt.resolvedUrl("."))
    return url.replace(/^file:\/\//, "")
  }
  readonly property string probePath: pluginDir + "bin/container-probe"

  Process {
    id: probeProcess
    running: false
    command: [root.probePath]

    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: root.apply(text)
    }
  }

  Timer {
    interval: Math.max(5, root.intervalSec) * 1000
    running: true
    repeat: true
    onTriggered: root.refresh()
  }

  Component.onCompleted: refresh()

  function refresh() {
    if (!probeProcess.running) probeProcess.running = true
  }

  function apply(output) {
    var parsed = null
    try {
      parsed = JSON.parse(String(output || ""))
    } catch (e) {
      parsed = null
    }
    if (!parsed || typeof parsed !== "object") {
      root.error = "probe returned no readable status"
      return
    }
    root.status = parsed
    root.error = parsed.error || ""
  }

  // Convenience views over the raw status.
  readonly property var surfaces: status && Array.isArray(status.surfaces)
    ? status.surfaces : []
  readonly property var notAdmitted: status
    && Array.isArray(status.notAdmitted) ? status.notAdmitted : []
  readonly property var fleet: status && Array.isArray(status.fleet)
    ? status.fleet : []
  // The index provenance (v0.5.2): {source, stale, fetchedAt,
  // reason} — the Fleet seat prints the staleness when the
  // probe's on-run refresh could not fetch the live index.
  readonly property var fleetIndex: status && status.fleetIndex
    ? status.fleetIndex : null
  readonly property var instances: status && Array.isArray(status.instances)
    ? status.instances : []
  readonly property var openInstances: instances.filter(
    function (i) { return i && i.state === "open" })
  readonly property string displayedId: status && status.displayed
    ? String(status.displayed) : ""
  readonly property var displayed: {
    for (var k = 0; k < openInstances.length; k++)
      if (openInstances[k].instanceId === displayedId)
        return openInstances[k]
    return null
  }
  readonly property var settings: status && status.settings
    ? status.settings : null
  readonly property var records: status && status.records
    ? status.records : null
  readonly property var recent: records && Array.isArray(records.recent)
    ? records.recent : []
  readonly property var refusals: records && Array.isArray(records.refusals)
    ? records.refusals : []
  readonly property var conversation: status && status.conversation
    ? status.conversation : null
  readonly property var thread: conversation
    && Array.isArray(conversation.thread) ? conversation.thread : []
  readonly property var server: conversation && conversation.server
    ? conversation.server : null
  readonly property bool memPresent: !!(status && status.mem
    && status.mem.present)
  readonly property var updateCheck: status && status.updateCheck
    ? status.updateCheck : null
  readonly property var fleetWidgets: status && status.widgets
    && Array.isArray(status.widgets.fleet)
    ? status.widgets.fleet : []
  // The file-form fleet widgets (§11 W10): path rows the
  // panel loads and hosts itself; per-surface rows ride
  // each surface entry's widgetFiles.
  readonly property var fleetWidgetFiles: status && status.widgets
    && Array.isArray(status.widgets.fleetFiles)
    ? status.widgets.fleetFiles : []

  function surfaceOf(instance) {
    if (!instance) return null
    for (var k = 0; k < surfaces.length; k++)
      if (surfaces[k].surface === instance.surface) return surfaces[k]
    return null
  }
}
