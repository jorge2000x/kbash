// Banner inline de alerta — wrapper do Kirigami.InlineMessage.
// Uso: alert { "texto", tone = "warning", title = "Atenção" }
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.InlineMessage {
    id: root

    property string tone: "info" // info | warning | error | positive
    property string title: ""

    readonly property int messageType: tone === "error" ? Kirigami.MessageType.Error
                                  : tone === "warning" ? Kirigami.MessageType.Warning
                                  : tone === "positive" ? Kirigami.MessageType.Positive
                                  : Kirigami.MessageType.Information

    type: root.messageType
    text: root.title !== "" ? root.title + ": " + root.text : root.text
    visible: text !== ""
    Layout.fillWidth: true
    showCloseButton: true
}
