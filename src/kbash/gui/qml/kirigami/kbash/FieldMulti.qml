// Campo de múltipla escolha — checkboxes ou chips.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: root

    property var fieldChoices: []
    property string fieldValue: ""
    property string fieldStyle: "checkbox"  // checkbox | chips

    signal selectionChanged(string value)

    Layout.fillWidth: true
    implicitHeight: loader.implicitHeight

    function currentList(): var {
        if (root.fieldValue === undefined || root.fieldValue === null || root.fieldValue === "")
            return []
        return String(root.fieldValue).split(",").filter(function(x) { return x !== ""; })
    }

    function toggle(item) {
        var current = root.currentList()
        var at = current.indexOf(item)
        if (at >= 0) current.splice(at, 1); else current.push(item)
        root.selectionChanged(current.join(","))
    }

    Loader {
        id: loader
        anchors.left: parent.left
        anchors.right: parent.right
        sourceComponent: root.fieldStyle === "chips" ? chipsComp : checkboxComp
    }

    Component {
        id: checkboxComp
        Flow {
            spacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.fieldChoices
                delegate: AppCheckBox {
                    text: modelData
                    checked: root.currentList().indexOf(modelData) >= 0
                    onToggled: root.toggle(modelData)
                }
            }
        }
    }

    Component {
        id: chipsComp
        Flow {
            spacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.fieldChoices
                delegate: AppButton {
                    text: modelData
                    variant: root.currentList().indexOf(modelData) >= 0 ? "primary" : "flat"
                    onClicked: root.toggle(modelData)
                }
            }
        }
    }
}
