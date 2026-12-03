import QtQuick

// A nonconforming widget: the root is not an Item.
QtObject {
  property string title: "Not an item"
  property string detail: "wrong root"
}
