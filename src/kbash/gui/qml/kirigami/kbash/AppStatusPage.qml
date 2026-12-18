// Tela de resultado/status final — sucesso, erro ou aviso.
// Uso: status_page { "Concluído!", tone = "positive", icon = "dialog-ok",
//                    details = "Detalhes...", action_text = "Fechar" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: root

    property string title: ""
    property string message: ""
    property string tone: "info" // info | positive | warning | error
    property string iconName: ""
    property string details: ""
    property string actionText: qsTr("Fechar")

    signal actionTriggered()

    spacing: Kirigami.Units.largeSpacing
    Layout.fillWidth: true
    Layout.alignment: Qt.AlignHCenter

    Kirigami.Icon {
        source: root.iconName !== "" ? root.iconName
                : root.tone === "positive" ? "dialog-ok"
                : root.tone === "error" ? "dialog-error"
                : root.tone === "warning" ? "dialog-warning"
                : "dialog-information"
        width: Kirigami.Units.iconSizes.huge * 2
        height: Kirigami.Units.iconSizes.huge * 2
        Layout.alignment: Qt.AlignHCenter
    }

    Kirigami.Heading {
        level: 2
        text: root.title
        horizontalAlignment: Text.AlignHCenter
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
    }

    Label {
        visible: root.message !== ""
        text: root.message
        horizontalAlignment: Text.AlignHCenter
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        opacity: 0.8
    }

    AppScrollView {
        visible: root.details !== ""
        Layout.fillWidth: true
        Layout.preferredHeight: 150

        TextEdit {
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.WordWrap
            font.family: "monospace"
            font.pixelSize: theme.smallFont
            text: root.details
            color: theme.text
        }
    }

    AppButton {
        text: root.actionText
        variant: root.tone === "error" ? "danger" : "primary"
        Layout.alignment: Qt.AlignHCenter
        onClicked: root.actionTriggered()
    }
}
