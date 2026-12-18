// Janela de um app Lua: uma tela só, montada com o que `tela()` devolve.
// Reaproveita os controles da GUI de scripts (módulo `kbash`).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

Kirigami.ApplicationWindow {
    id: window

    width: 720
    height: 700
    minimumWidth: 420
    minimumHeight: 360
    visible: true
    title: bridge.scriptName

    header: AppHeader {
        title: bridge.scriptName
        subtitle: bridge.scriptDescription
        iconName: bridge.scriptIcon
        iconFile: bridge.scriptIconFile
    }

    Action {
        shortcut: StandardKey.Quit
        onTriggered: window.close()
    }

    AppPage {
        anchors.fill: parent
        subheading: bridge.scriptDescription

        InlineMessage {
            Layout.fillWidth: true
            visible: bridge.errorText !== ""
            text: bridge.errorText
            tone: "error"
        }

        ColumnLayout {
            objectName: "tela"
            Layout.fillWidth: true
            spacing: 0
            // um botão rodando: nada mais é clicável até ele terminar
            enabled: !bridge.busy

            Repeater {
                model: bridge.widgets

                delegate: Item {
                    id: row
                    required property var model

                    Layout.fillWidth: true
                    implicitHeight: content.implicitHeight
                    // Margin inferior: zero para conectar com o próximo item do
                    // mesmo card; spacing normal entre cards e itens soltos.
                    // Só bottomMargin (topMargin sempre 0) para não dobrar o espaço.
                    Layout.bottomMargin: row.model.card_position === "last" || row.model.card_position === "none"
                        ? Kirigami.Units.largeSpacing : 0

                    readonly property bool inCard: row.model.card_position !== "none"
                    readonly property bool isFirst: row.model.card_position === "first"
                    readonly property bool isLast: row.model.card_position === "last"
                    readonly property bool isMiddle: row.model.card_position === "middle"

                    // Fundo do card: aparece quando o widget está dentro de um grupo.
                    // Estende verticalmente para dar respiro entre o conteúdo e a borda.
                    // Cantos arredondados apenas no primeiro (topo) e último (base).
                    Rectangle {
                        anchors.fill: parent
                        anchors.topMargin: row.inCard ? -Kirigami.Units.smallSpacing : 0
                        anchors.bottomMargin: row.inCard ? -Kirigami.Units.smallSpacing : 0
                        visible: row.inCard
                        // radius só nos cantos externos: first arredonda o topo,
                        // last arredonda a base, middle não arredonda nada.
                        radius: (row.isFirst || row.isLast) ? theme.cornerRadius : 0
                        color: theme.faint(theme.text)
                        border.width: 1
                        border.color: theme.faint(theme.text)
                        // Para first: cobre a base com quadrado (remove radius inferior).
                        // Para last: cobre o topo com quadrado (remove radius superior).
                        Rectangle {
                            visible: row.isFirst
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom
                            height: theme.cornerRadius
                            color: theme.faint(theme.text)
                        }
                        Rectangle {
                            visible: row.isLast
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            height: theme.cornerRadius
                            color: theme.faint(theme.text)
                        }
                    }

                    // Conteúdo da linha
                    ColumnLayout {
                        id: content
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.leftMargin: row.inCard ? Kirigami.Units.largeSpacing : 0
                        anchors.rightMargin: row.inCard ? Kirigami.Units.largeSpacing : 0
                        spacing: Kirigami.Units.smallSpacing

                        // Grupo: heading do card
                        Kirigami.Heading {
                            objectName: "group:" + row.model.label
                            level: 3
                            visible: row.model.type === "group"
                            text: row.model.label
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }

                        AppButton {
                            objectName: row.model.key
                            visible: row.model.type === "button"
                            text: row.model.label
                            variant: "primary"
                            onClicked: bridge.click(row.model.key)
                        }

                        OptionField {
                            objectName: "field:" + row.model.key
                            visible: row.model.type !== "button" && row.model.type !== "group"
                            optId: row.model.key
                            type: row.model.type
                            label: row.model.label
                            value: row.model.value
                            choices: row.model.choices
                            required: false
                            error: row.model.error
                            help: row.model.help
                            minimum: row.model.minimum
                            maximum: row.model.maximum
                            step: row.model.step
                            filters: row.model.filters
                            multiple: row.model.multiple
                            url: row.model.url
                        }
                    }
                }
            }
        }

        BusyIndicator {
            running: bridge.busy
            visible: bridge.busy
            Layout.alignment: Qt.AlignHCenter
        }

        OutputPanel {
            text: bridge.output
        }
    }

    PromptDialog {
        id: promptDialog
    }

    ProgressWinDialog {}

    Connections {
        target: bridge
        function onPromptRequested(requestId, kind, text, label, defaultValue, choices, multi, secret, minimum, maximum) {
            promptDialog.requestId = requestId
            promptDialog.kind = kind
            promptDialog.promptText = text
            promptDialog.promptLabel = label
            promptDialog.promptDefault = defaultValue
            promptDialog.promptChoices = choices
            promptDialog.promptMulti = multi
            promptDialog.promptSecret = secret
            promptDialog.promptMin = minimum || ""
            promptDialog.promptMax = maximum || ""
            promptDialog.open()
        }
        function onNotifyRaised(text, level) {
            window.showPassiveNotification(text, level === "error" || level === "warn" ? "long" : "short")
        }
    }

    onClosing: bridge.shutdown()
}
