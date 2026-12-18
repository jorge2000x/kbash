// Fachada de interruptor — Kirigami.
// Sem Kirigami.Switch (não existe): QtQuick.Controls.
// Cores via Kirigami.Theme (funciona com qualquer estilo QQC2, não só Breeze).
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

Switch {
    id: control

    // rótulo padrão só enquanto o chamador não definir `text`
    // próprio: depois o dele manda.
    property bool _defaultLabel: text === ""

    Component.onCompleted: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")
    onToggled: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")

    // indicator padrão do QQC2; as cores vêm do estilo ativo.
    // Para customizar cores sem depender do Breeze, sobrescreva `indicator`
    // no chamador se necessário.
}
