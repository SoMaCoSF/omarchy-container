import QtQuick
import Quickshell

// somacomarchy.container service: the headless owner of the
// container probe. Mounted at startup (manifest keepLoaded:
// true). It keeps the probe warm so the panel opens on fresh
// state. It owns no surface's lifecycle: admitting, detaching
// and closing instances are the panel's acts through its verbs.
Item {
  id: root
  visible: false

  property var settings: ({})

  readonly property int refreshIntervalSec: settings
    && settings.refreshIntervalSec ? Number(settings.refreshIntervalSec) : 15

  Probe {
    id: probe
    intervalSec: root.refreshIntervalSec
  }

  readonly property var status: probe.status

  function refresh() {
    probe.refresh()
  }

  // The container's own IPC target (the fleet's front door):
  // the target is the plugin id, the first-party convention, so
  //   omarchy-shell somacomarchy.container open
  // summons the container the same way a click on the bar
  // widget does. The handler lives here because keepLoaded
  // keeps this service (and therefore the target) mounted
  // between summons. The service owns no window — the panel
  // entry point is host-loaded — so each function delegates to
  // the shell's own summon/hide/toggle verbs for this plugin.
  IpcHandler {
    target: "somacomarchy.container"

    function open(): string {
      Quickshell.execDetached(["omarchy-shell", "shell", "summon",
                               "somacomarchy.container", "{}"])
      return "summoned"
    }

    function close(): string {
      Quickshell.execDetached(["omarchy-shell", "shell", "hide",
                               "somacomarchy.container"])
      return "hidden"
    }

    function toggle(): string {
      Quickshell.execDetached(["omarchy-shell", "shell", "toggle",
                               "somacomarchy.container"])
      return "toggled"
    }
  }
}
