// Janela de um app Lua: uma tela só, montada com o que `tela()` devolve.
// Usa Kirigami.FormLayout e cards para groups.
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

        ToolButton {
            visible: bridge.appMenu.length > 0
            icon.name: "open-menu"
            onClicked: menu.popup()

            Menu {
                id: menu
                Repeater {
                    model: bridge.appMenu
                    delegate: MenuItem {
                        required property var modelData
                        text: modelData[0]
                        onTriggered: bridge.menuAction(modelData[1])
                    }
                }
            }
        }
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
            enabled: !bridge.busy

            Kirigami.PlaceholderMessage {
                visible: bridge.widgets.rowCount() === 0
                icon.name: "dialog-information"
                text: qsTr("Nenhum campo disponível")
                explanation: qsTr("O script não declarando widgets na tela.")
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignHCenter
            }

            // Renderiza sections (cards para groups)
            Repeater {
                model: bridge.sections

                delegate: Rectangle {
                    required property var modelData

                    Layout.fillWidth: true
                    visible: modelData.widgets.length > 0 || modelData.groupLabel !== ""
                    height: sectionContent.implicitHeight + Kirigami.Units.largeSpacing * 2
                    color: modelData.groupLabel !== "" ? Kirigami.Theme.backgroundColor : "transparent"
                    border.color: modelData.groupLabel !== "" ? Kirigami.Theme.separatorColor : "transparent"
                    border.width: modelData.groupLabel !== "" ? 1 : 0
                    radius: modelData.groupLabel !== "" ? Kirigami.Units.cornerRadius : 0

                    ColumnLayout {
                        id: sectionContent
                        anchors.fill: parent
                        anchors.margins: modelData.groupLabel !== "" ? Kirigami.Units.largeSpacing : 0
                        spacing: Kirigami.Units.largeSpacing

                        // Header do group (se houver)
                        ColumnLayout {
                            visible: modelData.groupLabel !== ""
                            Layout.fillWidth: true
                            spacing: Kirigami.Units.smallSpacing

                            Kirigami.Heading {
                                objectName: "group:" + modelData.groupKey
                                level: 3
                                text: modelData.groupLabel
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }

                            Kirigami.Separator {
                                Layout.fillWidth: true
                            }
                        }

                        // Widgets da section
                        Repeater {
                            model: modelData.widgets

                            delegate: Loader {
                                required property var modelData

                                Layout.fillWidth: true
                                sourceComponent: {
                                    if (modelData.type === "button") return buttonComp
                                    if (modelData.type === "alert") return alertComp
                                    if (modelData.type === "status") return statusComp
                                    if (modelData.type === "summary") return summaryComp
                                    if (modelData.type === "code") return codeComp
                                    if (modelData.type === "tabs") return tabsComp
                                    if (modelData.type === "table") return tableComp
                                    if (modelData.type === "steps") return stepsComp
                                    if (modelData.type === "divider") return dividerComp
                                    if (modelData.type === "image") return imageComp
                                    if (modelData.type === "progress") return progressComp
                                    if (modelData.type === "list") return listComp
                                    if (modelData.type === "section") return sectionComp
                                    if (modelData.type === "status_page") return statusPageComp
                                    return fieldComp
                                }

                                Component {
                                    id: buttonComp
                                    AppButton {
                                        objectName: modelData.key
                                        text: modelData.label
                                        variant: modelData.variant !== "" ? modelData.variant : "primary"
                                        iconGlyph: modelData.icon
                                        tooltipText: modelData.tooltip
                                        enabled: modelData.enabled
                                        onClicked: {
                                            if (modelData.confirm !== "") {
                                                confirmDialog.confirmText = modelData.confirm
                                                confirmDialog.buttonKey = modelData.key
                                                confirmDialog.open()
                                            } else {
                                                bridge.click(modelData.key)
                                            }
                                        }
                                    }
                                }

                                Component {
                                    id: alertComp
                                    AppAlert {
                                        text: modelData.label
                                        tone: modelData.tone !== "" ? modelData.tone : "info"
                                        title: modelData.title
                                    }
                                }

                                Component {
                                    id: statusComp
                                    AppStatus {
                                        label: modelData.label
                                        value: modelData.value
                                        tone: modelData.tone !== "" ? modelData.tone : "neutral"
                                    }
                                }

                                Component {
                                    id: summaryComp
                                    AppSummary {
                                        entries: modelData.entries
                                    }
                                }

                                Component {
                                    id: codeComp
                                    AppCode {
                                        code: modelData.value
                                        title: modelData.title
                                    }
                                }

                                Component {
                                    id: tabsComp
                                    AppTabs {
                                        tabs: modelData.tabs
                                        bridge: bridge
                                    }
                                }

                                Component {
                                    id: tableComp
                                    AppTable {
                                        columns: modelData.columns
                                        rows: modelData.rows
                                        onRowSelected: function(index) {
                                            bridge.setOption(modelData.key, String(index))
                                        }
                                    }
                                }

                                Component {
                                    id: stepsComp
                                    AppSteps {
                                        steps: modelData.steps_list
                                        currentStep: parseInt(modelData.value) || 0
                                        onStepChanged: function(index) {
                                            bridge.setOption(modelData.key, String(index))
                                        }
                                    }
                                }

                                Component {
                                    id: dividerComp
                                    AppDivider {}
                                }

                                Component {
                                    id: imageComp
                                    AppImage {
                                        source: modelData.source
                                        iconName: modelData.icon
                                    }
                                }

                                Component {
                                    id: listComp
                                    AppList {
                                        items: modelData.items
                                        onItemSelected: function(index, data) {
                                            bridge.setOption(modelData.key, String(index))
                                        }
                                    }
                                }

                                Component {
                                    id: progressComp
                                    AppProgress {
                                        label: modelData.label
                                        value: parseFloat(modelData.value) || 0
                                        text: modelData.text
                                        indeterminate: modelData.indeterminate
                                    }
                                }

                                Component {
                                    id: sectionComp
                                    AppSection {
                                        title: modelData.label
                                        collapsed: modelData.collapsed
                                    }
                                }

                                Component {
                                    id: statusPageComp
                                    AppStatusPage {
                                        title: modelData.title !== "" ? modelData.title : modelData.label
                                        message: modelData.value
                                        tone: modelData.tone !== "" ? modelData.tone : "info"
                                        iconName: modelData.icon
                                        details: modelData.details
                                        actionText: modelData.action_text !== "" ? modelData.action_text : qsTr("Fechar")
                                        onActionTriggered: bridge.click(modelData.key)
                                    }
                                }

                                Component {
                                    id: fieldComp
                                    OptionField {
                                        objectName: "field:" + modelData.key
                                        optId: modelData.key
                                        type: modelData.type
                                        label: modelData.label
                                        value: modelData.value
                                        choices: modelData.choices
                                        required: false
                                        error: modelData.error
                                        help: modelData.help
                                        minimum: modelData.minimum
                                        maximum: modelData.maximum
                                        step: modelData.step
                                        filters: modelData.filters
                                        multiple: modelData.multiple
                                        url: modelData.url
                                        enabled: modelData.enabled
                                        readonly: modelData.readonly
                                        placeholder: modelData.placeholder
                                        style: modelData.style
                                        mode: modelData.mode
                                    }
                                }
                            }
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
