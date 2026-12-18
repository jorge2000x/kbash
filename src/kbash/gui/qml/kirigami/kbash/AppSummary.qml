// Lista de resumo chave → valor.
// Uso: summary { { "Perfil", "Recommended" }, { "Backup", "Sim" } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: root

    property var entries: [] // [[key, value], ...]

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Repeater {
        model: root.entries

        delegate: RowLayout {
            required property var modelData

            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing

            Label {
                text: modelData[0]
                opacity: 0.7
                Layout.preferredWidth: Math.max(120, implicitWidth)
            }

            Label {
                text: modelData[1]
                Layout.fillWidth: true
            }
        }
    }
}
