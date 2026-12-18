// Indicador de status — ponto colorido + texto.
// Uso: status { "Serviço", value = "ativo", tone = "positive" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root

    property string label: ""
    property string value: ""
    property string tone: "neutral" // neutral | positive | warning | error

    readonly property color dotColor: tone === "positive" ? Kirigami.Theme.positiveTextColor
                                     : tone === "warning" ? Kirigami.Theme.warningTextColor
                                     : tone === "error" ? Kirigami.Theme.negativeTextColor
                                     : Kirigami.Theme.disabledTextColor

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Rectangle {
        width: Kirigami.Units.smallSpacing * 2
        height: width
        radius: width / 2
        color: root.dotColor
        Layout.alignment: Qt.AlignVCenter
    }

    Label {
        text: root.label !== "" ? root.label + ": " + root.value : root.value
        Layout.fillWidth: true
    }
}
