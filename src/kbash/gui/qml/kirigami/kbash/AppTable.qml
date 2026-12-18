// Tabela de dados — lista estruturada.
// Uso: table { columns = { "Nome", "Status" }, rows = { { "app1", "ativo" }, ... } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: root

    property var columns: []
    property var rows: []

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

        delegate: RowLayout {
            required property var modelData

            Layout.fillWidth: true

            Repeater {
                model: modelData
                delegate: Label {
                    required property var modelData
                    text: modelData
                    Layout.fillWidth: true
                }
            }
        }
    }
}
