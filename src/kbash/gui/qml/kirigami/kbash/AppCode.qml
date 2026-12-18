// Bloco de código monoespaçado com botão copiar.
// Uso: code { "comando --flag", title = "Comando" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: root

    property string code: ""
    property string title: ""

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    RowLayout {
        Layout.fillWidth: true
        visible: root.title !== ""

        Label {
            text: root.title
            font.bold: true
            Layout.fillWidth: true
        }

        AppButton {
            text: qsTr("Copiar")
            iconName: "edit-copy"
            variant: "flat"
            onClicked: {
                if (typeof Clipboard !== "undefined")
                    Clipboard.setText(root.code)
            }
        }
    }

    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: codeLabel.implicitHeight + Kirigami.Units.largeSpacing * 2
        color: Kirigami.Theme.backgroundColor
        border.color: Kirigami.Theme.borderColor
        border.width: 1
        radius: Kirigami.Units.cornerRadius

        Label {
            id: codeLabel
            anchors.fill: parent
            anchors.margins: Kirigami.Units.largeSpacing
            text: root.code
            font.family: "monospace"
            wrapMode: Text.WordWrap
            color: Kirigami.Theme.textColor
        }
    }
}
