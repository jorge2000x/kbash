// Barra de progresso inline na tela.
// Uso: progress { "Instalando...", value = 0.4, text = "2/5" }
// Ou indeterminado: progress { indeterminate = true }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: root

    property string label: ""
    property double value: 0.0  // 0.0 a 1.0
    property string text: ""
    property bool indeterminate: false

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true
    visible: root.label !== "" || root.text !== "" || root.indeterminate

    Label {
        text: root.label
        visible: text !== ""
        Layout.fillWidth: true
    }

    ProgressBar {
        Layout.fillWidth: true
        from: 0
        to: 100
        value: root.indeterminate ? -1 : root.value * 100
        indeterminate: root.indeterminate
    }

    Label {
        text: root.text
        visible: text !== ""
        opacity: 0.7
        font.pixelSize: theme.smallFont
        Layout.alignment: Qt.AlignRight
    }
}
