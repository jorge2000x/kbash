// Abas (tabs) — NavigationTabBar do Kirigami.
// Uso: tabs { { "Geral", widgets = {...} }, { "Avançado", widgets = {...} } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: root

    property var tabs: []  // [[title, [widget_keys]], ...]

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Kirigami.NavigationTabBar {
        id: tabBar
        Layout.fillWidth: true

        Repeater {
            model: root.tabs
            delegate: Kirigami.TabButton {
                text: modelData[0]
                width: implicitWidth
            }
        }
    }

    // Conteúdo da aba ativa é renderizado pelo lua.qml
    // (precisa de acesso ao bridge para renderizar widgets)
}
