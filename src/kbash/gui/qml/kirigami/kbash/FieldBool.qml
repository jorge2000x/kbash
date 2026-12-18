// Campo booleano (switch).
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

AppSwitch {
    id: root

    property string fieldValue: ""

    signal toggledValue(bool value)

    checked: root.fieldValue === "1"
    onToggled: root.toggledValue(checked)
}
