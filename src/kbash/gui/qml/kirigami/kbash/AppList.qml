// Lista com itens selecionáveis.
// Uso: list { { "Item 1", "dados1" }, { "Item 2", "dados2" } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ListView {
    id: root

    property var items: []  // [[label, data], ...]
    property int currentIndex: -1

    signal itemSelected(int index, var data)

    Layout.fillWidth: true
    Layout.preferredHeight: Math.min(contentHeight, 200)
    clip: true

    model: root.items

    delegate: ItemDelegate {
        required property var modelData
        required property int index

        width: root.width
        highlighted: root.currentIndex === index

        contentItem: RowLayout {
            Label {
                text: modelData[0]
                Layout.fillWidth: true
            }
            Label {
                text: modelData[1] || ""
                opacity: 0.7
                font.pixelSize: theme.smallFont
            }
        }

        onClicked: {
            root.currentIndex = index
            root.itemSelected(index, modelData[1])
        }
    }

    ScrollBar.vertical: ScrollBar {}
}
