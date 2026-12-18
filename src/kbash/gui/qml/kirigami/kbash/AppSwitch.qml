// Fachada de interruptor — desenha o indicator com Rectangle básico.
// Não depende de org.kde.breeze.impl (que quebra quando o Breeze não está
// instalado e o estilo cai para Basic). Cores via Kirigami.Theme.
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

Switch {
    id: control

    focusPolicy: Qt.StrongFocus

    property bool _defaultLabel: text === ""

    Component.onCompleted: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")
    onCheckedChanged: if (_defaultLabel) text = checked ? qsTr("Sim") : qsTr("Não")

    indicator: Rectangle {
        implicitWidth: 36
        implicitHeight: 20
        radius: height / 2
        color: control.checked ? Kirigami.Theme.highlightColor
                               : theme.mix(Kirigami.Theme.backgroundColor,
                                           Kirigami.Theme.textColor, 0.18)
        border.width: 1
        border.color: control.checked ? Kirigami.Theme.highlightColor
                                      : Kirigami.Theme.textColor

        Rectangle {
            x: control.checked ? parent.width - width - 2 : 2
            y: 2
            width: parent.height - 4
            height: parent.height - 4
            radius: width / 2
            color: control.checked ? Kirigami.Theme.backgroundColor
                                   : Kirigami.Theme.textColor
            Behavior on x { NumberAnimation { duration: Kirigami.Units.shortDuration } }
        }
    }
}
