// Switch nativo do QtQuick.Controls — sem indicator customizado.
// O estilo ativo (Breeze ou Basic) desenha o indicator.
import QtQuick
import QtQuick.Controls

Switch {
    id: control

    focusPolicy: Qt.StrongFocus

    property bool _defaultLabel: text === ""

    Component.onCompleted: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")
    onCheckedChanged: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")
}
