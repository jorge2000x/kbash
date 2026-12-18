// Janela de um app Lua: uma tela só, montada com o que `tela()` devolve.
// Usa Kirigami.FormLayout para layout de formulário KDE.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

Kirigami.ApplicationWindow {
    id: window

    width: bridge.appWidth
    height: bridge.appHeight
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

    footer: ToolBar {
        visible: bridge.footerWidgets.rowCount() > 0

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: Kirigami.Units.largeSpacing
            anchors.rightMargin: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.smallSpacing

            Item { Layout.fillWidth: true }

            Repeater {
                model: bridge.footerWidgets

                delegate: AppButton {
                    required property var model
                    text: model.label
                    variant: model.tone !== "" ? model.tone : "default"
                    iconGlyph: model.icon
                    tooltipText: model.tooltip
                    enabled: model.enabled
                    onClicked: {
                        if (model.confirm !== "") {
                            confirmDialog.confirmText = model.confirm
                            confirmDialog.buttonKey = model.key
                            confirmDialog.open()
                        } else {
                            bridge.click(model.key)
                        }
                    }
                }
            }
        }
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

        Kirigami.FormLayout {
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
                Layout.columnSpan: 2
                Layout.alignment: Qt.AlignHCenter
            }

            Repeater {
                model: bridge.widgets

                delegate: DelegateChooser {
                    role: "type"

                    DelegateChoice {
                        roleValue: "group"
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            Layout.columnSpan: 2
                            Layout.topMargin: Kirigami.Units.largeSpacing
                            Layout.bottomMargin: Kirigami.Units.smallSpacing
                            height: groupContent.implicitHeight + Kirigami.Units.largeSpacing * 2
                            color: Kirigami.Theme.backgroundColor
                            border.color: Kirigami.Theme.borderColor
                            border.width: 1
                            radius: Kirigami.Units.cornerRadius

                            ColumnLayout {
                                id: groupContent
                                anchors.fill: parent
                                anchors.margins: Kirigami.Units.largeSpacing
                                spacing: Kirigami.Units.smallSpacing

                                Kirigami.Heading {
                                    objectName: "group:" + model.label
                                    level: 3
                                    text: model.label
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }

                                Kirigami.Separator {
                                    Layout.fillWidth: true
                                }
                            }
                        }
                    }

                    DelegateChoice {
                        roleValue: "button"
                        delegate: AppButton {
                            objectName: model.key
                            text: model.label
                            variant: model.variant !== "" ? model.variant : "primary"
                            iconGlyph: model.icon
                            tooltipText: model.tooltip
                            enabled: model.enabled
                            Layout.columnSpan: 2
                            onClicked: {
                                if (model.confirm !== "") {
                                    confirmDialog.confirmText = model.confirm
                                    confirmDialog.buttonKey = model.key
                                    confirmDialog.open()
                                } else {
                                    bridge.click(model.key)
                                }
                            }
                        }
                    }

                    DelegateChoice {
                        roleValue: "alert"
                        delegate: AppAlert {
                            text: model.label
                            tone: model.tone !== "" ? model.tone : "info"
                            title: model.title
                            Layout.columnSpan: 2
                        }
                    }

                    DelegateChoice {
                        roleValue: "status"
                        delegate: AppStatus {
                            label: model.label
                            value: model.value
                            tone: model.tone !== "" ? model.tone : "neutral"
                            Layout.columnSpan: 2
                        }
                    }

                    DelegateChoice {
                        roleValue: "summary"
                        delegate: AppSummary {
                            entries: model.entries
                            Layout.columnSpan: 2
                        }
                    }

                    DelegateChoice {
                        roleValue: "code"
                        delegate: AppCode {
                            code: model.value
                            title: model.title
                            Layout.columnSpan: 2
                        }
                    }

                    DelegateChoice {
                        roleValue: "footer_button"
                        delegate: Item { visible: false; height: 0 }
                    }

                    DelegateChoice {
                        delegate: OptionField {
                            objectName: "field:" + model.key
                            optId: model.key
                            type: model.type
                            label: model.label
                            value: model.value
                            choices: model.choices
                            required: false
                            error: model.error
                            help: model.help
                            minimum: model.minimum
                            maximum: model.maximum
                            step: model.step
                            filters: model.filters
                            multiple: model.multiple
                            url: model.url
                            enabled: model.enabled
                            readonly: model.readonly
                            placeholder: model.placeholder
                            style: model.style
                            mode: model.mode
                            Layout.columnSpan: 2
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
            collapsible: true
        }
    }

    PromptDialog {
        id: promptDialog
    }

    Kirigami.PromptDialog {
        id: confirmDialog
        property string buttonKey: ""
        property string confirmText: ""
        title: qsTr("Confirmar")
        standardButtons: Kirigami.Dialog.Yes | Kirigami.Dialog.No
        onAccepted: bridge.click(buttonKey)
    }

    ProgressWinDialog {}

    Connections {
        target: bridge
        function onPromptRequested(request) {
            promptDialog.requestId = request.id
            promptDialog.kind = request.kind
            promptDialog.promptText = request.text
            promptDialog.promptLabel = request.label
            promptDialog.promptDefault = request.default
            promptDialog.promptChoices = request.choices
            promptDialog.promptMulti = request.multi
            promptDialog.promptSecret = request.secret
            promptDialog.promptMin = request.minimum || ""
            promptDialog.promptMax = request.maximum || ""
            promptDialog.promptAcceptText = request.acceptText || ""
            promptDialog.promptRejectText = request.rejectText || ""
            promptDialog.promptDanger = request.danger || false
            promptDialog.open()
        }
        function onNotifyRaised(text, level) {
            window.showPassiveNotification(text, level === "error" || level === "warn" ? "long" : "short")
        }
    }

    onClosing: bridge.shutdown()
}
