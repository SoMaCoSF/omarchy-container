// Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
import QtQuick
import Quickshell
import qs.Commons
import qs.Ui

// somacomarchy.container bar widget: one glanceable line of
// container state, from the same probe the panel reads.
//
//   instances open -> gold dot + the open count (gold means
//                     live/active: instances are admitted and
//                     open under this host)
//   none open      -> "panels" dimmed
//   unknown        -> "panels …" (not probed yet)
//
// Left click summons/hides the container through the shell's
// documented IPC (omarchy-shell shell toggle <id>). Right
// click re-probes immediately. The widget runs its own Probe
// rather than depending on a service lookup: the bridge
// pattern the fleet's panels use.
BarWidget {
  id: root
  moduleName: "somacomarchy.container"

  readonly property int refreshIntervalSec: Number(setting("refreshIntervalSec", 15))

  Probe {
    id: probe
    intervalSec: Math.max(root.refreshIntervalSec, 20)
  }

  readonly property int openCount: probe.openInstances.length
  readonly property string label: {
    if (!probe.status) return "panels …"
    if (root.openCount > 0) return "panels " + root.openCount
    return "panels"
  }

  visible: true
  implicitWidth: row.implicitWidth + Style.space(14)
  implicitHeight: barSize

  Row {
    id: row
    anchors.centerIn: parent
    spacing: Style.space(6)

    Text {
      anchors.verticalCenter: parent.verticalCenter
      text: root.openCount > 0 ? "●" : "○"
      color: root.openCount > 0 ? Color.accent
        : Qt.darker(root.bar.barForeground, 1.6)
      font.family: root.bar.fontFamily
      font.pixelSize: Style.font.caption
    }

    Text {
      anchors.verticalCenter: parent.verticalCenter
      text: root.label
      color: root.bar.barForeground
      font.family: root.bar.fontFamily
      font.pixelSize: Style.font.caption
    }
  }

  MouseArea {
    anchors.fill: parent
    acceptedButtons: Qt.LeftButton | Qt.RightButton
    onClicked: function (mouse) {
      if (mouse.button === Qt.RightButton) probe.refresh()
      else Quickshell.execDetached(["omarchy-shell", "shell",
        "toggle", "somacomarchy.container"])
    }
  }
}
