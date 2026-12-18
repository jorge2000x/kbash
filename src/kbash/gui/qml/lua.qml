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
            spacing: Kirigami.Units.largeSpacing
            // um botão rodando: nada mais é clicável até ele terminar
            enabled: !bridge.busy

            // Mensagem de estado vazio quando não há widgets
            Kirigami.PlaceholderMessage {
                visible: bridge.widgets.rowCount() === 0
                icon.name: "dialog-information"
                text: qsTr("Nenhum campo disponível")
                explanation: qsTr("O script não declarando widgets na tela.")
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignHCenter
            }

            Repeater {
                model: bridge.widgets

                delegate: ColumnLayout {
                    id: row
                    required property var model

                    Layout.fillWidth: true

                    // Grupo: heading com separador Kirigami
                    ColumnLayout {
                        visible: row.model.type === "group"
                        Layout.fillWidth: true
                        Layout.topMargin: Kirigami.Units.largeSpacing
                        spacing: Kirigami.Units.smallSpacing

                        Kirigami.Heading {
                            objectName: "group:" + row.model.label
                            level: 3
                            text: row.model.label
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }

                        Kirigami.Separator {
                            Layout.fillWidth: true
                        }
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
