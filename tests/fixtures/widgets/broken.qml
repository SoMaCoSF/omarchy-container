import QtQuick

// A broken widget: the root Item never closes.
Item {
  readonly property string title: "Broken"
  readonly property string detail: "never seen"
