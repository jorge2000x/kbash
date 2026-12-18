// Cabeçalho da janela. A `Kirigami.ApplicationWindow` só desenha a barra nativa quando o
// `pageStack` tem páginas; aqui o conteúdo é uma página só, então a barra é um `ToolBar`
// com `Kirigami.Heading` (sem `anchors.fill` em item de Layout, que truncava o título).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ToolBar {
    id: root

    property string title: ""
    property string subtitle: ""
    property string iconName: ""
    property string iconFile: ""
    default property alias actions: actionRow.data

    visible: root.title !== ""

    // esquema de cores de cabeçalho do Kirigami, como a barra de uma janela KDE
    Kirigami.Theme.colorSet: Kirigami.Theme.Header
    Kirigami.Theme.inherit: false

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: Kirigami.Units.largeSpacing * 2
        anchors.rightMargin: Kirigami.Units.largeSpacing * 2
        anchors.topMargin: Kirigami.Units.smallSpacing
        anchors.bottomMargin: Kirigami.Units.smallSpacing
        spacing: Kirigami.Units.largeSpacing

        AppIcon {
            name: root.iconName
            source: root.iconFile
            Layout.alignment: Qt.AlignVCenter
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0

            Kirigami.Heading {
                level: 2
                text: root.title
                elide: Text.ElideRight
                Layout.fillWidth: true
            }

            Label {
                visible: root.subtitle !== ""
                text: root.subtitle
                elide: Text.ElideRight
                opacity: 0.7
                font.pixelSize: theme.smallFont
                Layout.fillWidth: true
            }
        }

        RowLayout {
            id: actionRow
            spacing: Kirigami.Units.smallSpacing
            Layout.alignment: Qt.AlignVCenter
        }
    }
}
