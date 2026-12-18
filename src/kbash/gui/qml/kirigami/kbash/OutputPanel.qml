// Saída somente-leitura com rolagem, auto-scroll e botões Copiar/Limpar.
// Altura cresce com o conteúdo até `maxHeight`, depois rola.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: panel

    property string text: ""
    property int maxHeight: 240
    property bool collapsible: false
    property bool expanded: true

    Layout.fillWidth: true
    spacing: Kirigami.Units.smallSpacing
    visible: text !== ""

    RowLayout {
        Layout.fillWidth: true

        Label {
            text: qsTr("Saída")
            font.bold: true
            visible: panel.collapsible
        }

        Item { Layout.fillWidth: true }

        AppButton {
            text: qsTr("Copiar")
            iconGlyph: "edit-copy"
            variant: "flat"
            onClicked: bridge.copyToClipboard(panel.text)
        }

        AppButton {
            text: qsTr("Limpar")
            iconGlyph: "edit-clear"
            variant: "flat"
            onClicked: bridge.clearOutput()
        }

        AppButton {
            text: panel.expanded ? qsTr("Recolher") : qsTr("Expandir")
            iconGlyph: panel.expanded ? "go-up" : "go-down"
            variant: "flat"
            visible: panel.collapsible
            onClicked: panel.expanded = !panel.expanded
        }
    }

    AppScrollView {
        id: scrollView
        Layout.fillWidth: true
        Layout.preferredHeight: panel.expanded ? Math.min(output.implicitHeight + Kirigami.Units.smallSpacing * 2, panel.maxHeight) : 0
        visible: panel.expanded

        TextEdit {
            id: output
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.NoWrap
            font.family: "monospace"
            font.pixelSize: theme.smallFont
            color: theme.text
            text: panel.text
            Accessible.role: Accessible.StaticText
            Accessible.name: qsTr("Saída da ação")

            // Auto-scroll para o fim quando novo texto chega
            onTextChanged: {
                if (panel.visible && text !== "")
                    scrollView.contentItem.contentY = scrollView.contentItem.contentHeight
            }
        }
    }
}
