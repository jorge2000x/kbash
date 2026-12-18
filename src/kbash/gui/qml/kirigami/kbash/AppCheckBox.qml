// Fachada de caixa de seleção — desenha o indicator com Rectangle básico.
// Não depende de org.kde.breeze.impl (que quebra quando o Breeze não está
// instalado e o estilo cai para Basic). Cores via Kirigami.Theme.
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

CheckBox {
    id: control

    focusPolicy: Qt.StrongFocus

    indicator: Rectangle {
        implicitWidth: 20
        implicitHeight: 20
        radius: 4
        readonly property bool marcado: control.checkState !== Qt.Unchecked

        color: marcado
            ? Kirigami.Theme.highlightColor
            : theme.mix(Kirigami.Theme.backgroundColor, Kirigami.Theme.textColor, 0.35)
        border.width: 1
        border.color: marcado || control.down || control.visualFocus || control.hovered
            ? Kirigami.Theme.highlightColor
            : theme.hairline(Kirigami.Theme.textColor)

        // "check" desenhado com dois Rectangles (canto curto + longo)
        Rectangle {
            visible: parent.marcado
            width: 4
            height: 8
            radius: 2
            color: Kirigami.Theme.highlightedTextColor
            x: parent.width / 2 - 6
            y: parent.height / 2 - 2
            rotation: -45
        }
        Rectangle {
            visible: parent.marcado
            width: 4
            height: 14
            radius: 2
            color: Kirigami.Theme.highlightedTextColor
            x: parent.width / 2 - 2
            y: parent.height / 2 - 6
            rotation: 45
        }
    }
}
