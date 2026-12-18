// Campo de múltipla escolha (checkboxes).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Flow {
    id: root

    property var fieldChoices: []
    property string fieldValue: ""

    signal selectionChanged(string value)

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    function currentList(): var {
        if (root.fieldValue === undefined || root.fieldValue === null || root.fieldValue === "")
            return []
        return String(root.fieldValue).split(",").filter(function(x) { return x !== ""; })
    }

    Repeater {
        model: root.fieldChoices
        delegate: AppCheckBox {
            text: modelData
            checked: root.currentList().indexOf(modelData) >= 0
            onToggled: {
                var current = root.currentList()
                var at = current.indexOf(modelData)
                if (at >= 0) current.splice(at, 1); else current.push(modelData)
                root.selectionChanged(current.join(","))
            }
        }
    }
}
