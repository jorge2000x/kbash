// Abas (tabs) — NavigationTabBar + StackLayout para conteúdo.
// Uso: tabs { { "Geral", widgets = {...} }, { "Avançado", widgets = {...} } }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: root

    property var tabs: []  // [[title, [widget_data]], ...]
    property var bridge: null

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Kirigami.NavigationTabBar {
        id: tabBar
        Layout.fillWidth: true
        currentIndex: stack.currentIndex

        Repeater {
            model: root.tabs
            delegate: Kirigami.TabButton {
                text: modelData[0]
                width: implicitWidth
                onClicked: stack.currentIndex = index
            }
        }
    }

    StackLayout {
        id: stack
        Layout.fillWidth: true
        Layout.fillHeight: true

        Repeater {
            model: root.tabs

            delegate: ColumnLayout {
                required property var modelData
                required property int index

                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing

                Repeater {
                    model: modelData[1]

                    delegate: Loader {
                        required property var modelData

                        Layout.fillWidth: true
                        sourceComponent: {
                            if (modelData.type === "button") return buttonComp
                            if (modelData.type === "alert") return alertComp
                            if (modelData.type === "status") return statusComp
                            if (modelData.type === "summary") return summaryComp
                            if (modelData.type === "code") return codeComp
                            if (modelData.type === "table") return tableComp
                            if (modelData.type === "steps") return stepsComp
                            return fieldComp
                        }

                        Component {
                            id: buttonComp
                            AppButton {
                                text: modelData.label
                                variant: modelData.variant !== "" ? modelData.variant : "primary"
                                iconGlyph: modelData.icon
                                tooltipText: modelData.tooltip
                                enabled: modelData.enabled
                                onClicked: root.bridge.click(modelData.key)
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
                            id: tableComp
                            AppTable {
                                columns: modelData.columns
                                rows: modelData.rows
                            }
                        }

                        Component {
                            id: stepsComp
                            AppSteps {
                                steps: modelData.steps_list
                            }
                        }

                        Component {
                            id: fieldComp
                            OptionField {
                                optId: modelData.key
                                type: modelData.type
                                label: modelData.label
                                value: modelData.value
                                choices: modelData.choices
                                error: modelData.error
                                help: modelData.help
                                minimum: modelData.minimum
                                maximum: modelData.maximum
                                step: modelData.step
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
