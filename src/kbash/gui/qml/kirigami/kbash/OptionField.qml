// Campo de opção por tipo — estilo FormLayout (rótulo à esquerda, campo à direita).
// Cada tipo de campo é instanciado só quando necessário via Loader.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import kbash

ColumnLayout {
    id: root

    property string optId
    property string type
    property string label
    property string value
    property var choices
    property bool required
    property string error
    property string help
    property string minimum: ""
    property string maximum: ""
    property string step: ""
    property var filters
    property string pattern: ""
    property string minlen: ""
    property string maxlen: ""
    property bool multiple: false
    property string url: ""
    property bool enabled: true
    property bool readonly: false
    property string placeholder: ""
    property string style: ""
    property string mode: ""

    readonly property bool isDisplay: root.type === "paragraph" || root.type === "link"
    readonly property bool hasLabel: !root.isDisplay && root.label !== ""

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    // Linha principal: rótulo à esquerda + campo à direita (estilo FormLayout KDE)
    RowLayout {
        Layout.fillWidth: true
        spacing: Kirigami.Units.largeSpacing

        Label {
            text: root.label + (root.required ? " *" : "")
            visible: root.hasLabel
            elide: Text.ElideRight
            Layout.preferredWidth: Math.max(140, implicitWidth)
            Layout.alignment: Qt.AlignTop
            Layout.topMargin: Kirigami.Units.smallSpacing
            Accessible.name: root.label
        }

        Loader {
            id: fieldLoader
            Layout.fillWidth: true
            enabled: root.enabled
            sourceComponent: {
                if (root.type === "slider") return sliderComp
                if (root.type === "bool") return boolComp
                if (root.type === "choice") return choiceComp
                if (root.type === "multi") return multiComp
                if (root.type === "paragraph") return paragraphComp
                if (root.type === "link") return linkComp
                return textComp
            }

            Component {
                id: textComp
                FieldText {
                    fieldType: root.type
                    fieldValue: root.value
                    fieldPattern: root.pattern
                    fieldMinlen: root.minlen
                    fieldMaxlen: root.maxlen
                    fieldSecret: root.type === "password"
                    fieldMultiline: root.type === "text"
                    fieldReadonly: root.readonly
                    fieldMode: root.mode
                    showBrowseButton: root.type === "path" || root.type === "file"
                    fieldMinimum: root.minimum
                    fieldMaximum: root.maximum
                    fieldStep: root.step
                    fieldPlaceholder: root.placeholder !== "" ? root.placeholder
                                    : root.type === "date" ? qsTr("AAAA-MM-DD")
                                    : root.type === "time" ? qsTr("HH:MM")
                                    : root.type === "file" ? qsTr("Caminho do arquivo")
                                    : ""
                    onTextEdited: function(text) { bridge.setOption(root.optId, text) }
                    onBrowseRequested: {
                        if (root.type === "file")
                            bridge.pickOpenFile(root.optId, qsTr("Escolher arquivo"), root.multiple, root.mode)
                        else
                            bridge.pickFolder(root.optId, qsTr("Escolher pasta"))
                    }
                }
            }

            Component {
                id: sliderComp
                FieldSlider {
                    fieldValue: root.value
                    fieldMinimum: root.minimum
                    fieldMaximum: root.maximum
                    fieldStep: root.step
                    onValueChanged: function(v) { bridge.setOption(root.optId, v) }
                }
            }

            Component {
                id: boolComp
                FieldBool {
                    fieldValue: root.value
                    onToggledValue: function(v) { bridge.setOption(root.optId, v ? "1" : "0") }
                }
            }

            Component {
                id: choiceComp
                FieldChoice {
                    fieldChoices: root.choices
                    fieldValue: root.value
                    fieldStyle: root.style
                    onChoiceSelected: function(v) { bridge.setOption(root.optId, v) }
                }
            }

            Component {
                id: multiComp
                FieldMulti {
                    fieldChoices: root.choices
                    fieldValue: root.value
                    fieldStyle: root.style
                    onSelectionChanged: function(v) { bridge.setOption(root.optId, v) }
                }
            }

            Component {
                id: paragraphComp
                Label {
                    text: root.label
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }

            Component {
                id: linkComp
                Label {
                    text: root.label
                    color: Kirigami.Theme.linkColor
                    font.underline: true
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    focusPolicy: Qt.StrongFocus
                    Accessible.role: Accessible.Link
                    Accessible.name: root.label
                    Accessible.onPressAction: bridge.openLink(root.url)
                    Keys.onReturnPressed: bridge.openLink(root.url)
                    Keys.onSpacePressed: bridge.openLink(root.url)
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: bridge.openLink(root.url)
                    }
                }
            }
        }
    }

    // Reply do file picker — só ativo para campos de arquivo/pasta
    Connections {
        target: bridge
        enabled: root.type === "file" || root.type === "path"
        function onFilePicked(token, paths) {
            if (token !== root.optId || paths.length === 0)
                return
            if (root.type === "path" || !root.multiple)
                bridge.setOption(root.optId, paths[0])
            else
                bridge.setOption(root.optId, paths.join("\n"))
        }
    }

    // --- Ajuda ---
    Label {
        text: root.help
        visible: text !== "" && !root.isDisplay
        opacity: 0.65
        font.pixelSize: theme.smallFont
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
        Layout.leftMargin: root.hasLabel ? Math.max(140, implicitWidth) + Kirigami.Units.largeSpacing : 0
    }

    // --- Erro ---
    Label {
        Layout.fillWidth: true
        visible: root.error !== ""
        text: root.error
        color: theme.error
        font.pixelSize: theme.smallFont
        wrapMode: Text.WordWrap
        Layout.leftMargin: root.hasLabel ? Math.max(140, implicitWidth) + Kirigami.Units.largeSpacing : 0
    }
}
