// Tabela de dados — lista estruturada com seleção.
// Uso: table { columns = { "Nome", "Status" }, rows = { { "app1", "ativo" }, ... } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: root

    property var columns: []
    property var rows: []
    property int selectedIndex: -1

    signal rowSelected(int index)

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    // Header
    RowLayout {
        Layout.fillWidth: true
        visible: root.columns.length > 0

        Repeater {
            model: root.columns
            delegate: Label {
                required property var modelData
                text: modelData
                font.bold: true
                Layout.fillWidth: true
            }
        }
    }

    Kirigami.Separator {
        Layout.fillWidth: true
        visible: root.columns.length > 0
    }

    // Linhas
    Repeater {
        model: root.rows

        delegate: ItemDelegate {
            required property var modelData
            required property int index

            Layout.fillWidth: true
            highlighted: root.selectedIndex === index

            contentItem: RowLayout {
                Repeater {
                    model: modelData
                    delegate: Label {
                        required property var modelData
                        text: modelData
                        Layout.fillWidth: true
                    }
                }
            }

            onClicked: {
                root.selectedIndex = index
                root.rowSelected(index)
            }
        }
    }
}
