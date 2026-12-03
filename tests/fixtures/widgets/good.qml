import QtQuick

// A conforming widget: root Item, title + detail +
// titleClicked, subset-only (it never touches center).
Item {
  property int clicks: 0
  readonly property string title: "Good"
  readonly property string detail: "clicks " + clicks
  function titleClicked() { clicks += 1 }
}
