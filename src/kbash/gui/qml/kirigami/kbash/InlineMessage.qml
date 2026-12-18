// Fachada de mensagem inline — Kirigami (erro/aviso/info/estado vazio).
// Suporta ações customizáveis via propriedade actions.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.InlineMessage {
    id: root

    property string tone: "info" // info | warning | error | positive
    property var actions: []  // [{ text: "...", onTriggered: function() {...} }, ...]
    default property alias content: extra.data

    readonly property int messageType: tone === "error" ? Kirigami.MessageType.Error
                                  : tone === "warning" ? Kirigami.MessageType.Warning
                                  : tone === "positive" ? Kirigami.MessageType.Positive
                                  : Kirigami.MessageType.Information

    type: root.messageType
    showCloseButton: true
    // `children` não notifica: ligar a `data` (que o Item emite ao
    // ganhar/pedir filhos) é o que faz o `visible` reavaliar quando
    // conteúdo entra depois da criação.
    visible: text !== "" || extra.data.length > 0
    Layout.fillWidth: true

    ColumnLayout {
        id: extra
        spacing: theme.smallSpacing
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true
            visible: root.actions.length > 0

            Item { Layout.fillWidth: true }

            Repeater {
                model: root.actions
                delegate: AppButton {
                    text: modelData.text
                    variant: "flat"
                    onClicked: modelData.onTriggered()
                }
            }
        }
    }
}
