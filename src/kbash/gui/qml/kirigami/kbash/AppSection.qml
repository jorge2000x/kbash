// Seção recolhível (expander/accordion).
// Uso: section { "Opções avançadas", collapsed = true, ... }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: root

    property string title: ""
    property bool collapsed: false
    default property alias content: bodyColumn.data

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    RowLayout {
        Layout.fillWidth: true

        ToolButton {
            icon.name: root.collapsed ? "go-next" : "go-down"
            onClicked: root.collapsed = !root.collapsed
        }

        Label {
            text: root.title
            font.bold: true
            Layout.fillWidth: true
        }
    }

    Kirigami.Separator {
        Layout.fillWidth: true
    }

    ColumnLayout {
        id: bodyColumn
        visible: !root.collapsed
        Layout.fillWidth: true
        spacing: Kirigami.Units.largeSpacing
    }
}
