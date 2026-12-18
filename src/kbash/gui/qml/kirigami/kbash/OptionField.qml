// Campo de opção por tipo — orquestra os componentes Field*.
// Cada tipo de campo tem seu componente dedicado; este arquivo só decide
// qual renderizar e passar as propriedades.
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

    readonly property bool isDisplay: root.type === "paragraph" || root.type === "link"

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    // Rótulo do campo
    RowLayout {
        Layout.fillWidth: true
        spacing: Kirigami.Units.smallSpacing
        visible: !root.isDisplay

        Label {
            text: root.label + (root.required ? " *" : "")
            elide: Text.ElideRight
            Layout.fillWidth: true
            Accessible.name: root.label
        }
    }

    // --- Campos de texto (string, path, file, number, date, time, password, text) ---
    FieldText {
        visible: root.type === "string" || root.type === "path" || root.type === "file"
              || root.type === "number" || root.type === "date" || root.type === "time"
              || root.type === "password" || root.type === "text"
        fieldType: root.type
        fieldValue: root.value
        fieldPattern: root.pattern
        fieldMinlen: root.minlen
        fieldMaxlen: root.maxlen
        fieldSecret: root.type === "password"
        fieldMultiline: root.type === "text"
        fieldPlaceholder: root.type === "date" ? qsTr("AAAA-MM-DD")
                        : root.type === "time" ? qsTr("HH:MM")
                        : root.type === "file" ? qsTr("Caminho do arquivo")
                        : ""
        onTextEdited: function(text) { bridge.setOption(root.optId, text) }
    }

    // Botão "Procurar…" para path/file
    AppButton {
        visible: root.type === "path" || root.type === "file"
        text: qsTr("Procurar…")
        variant: "default"
        Layout.alignment: Qt.AlignLeft
        onClicked: {
            if (root.type === "file")
                bridge.pickOpenFile(root.optId, qsTr("Escolher arquivo"), root.multiple)
            else
                bridge.pickFolder(root.optId, qsTr("Escolher pasta"))
        }
    }

    Connections {
        target: bridge
        enabled: root.type === "file" || root.type === "path"
        function onFilePicked(token, paths) {
            if (token !== root.optId || paths.length === 0)
                return
            if (root.type === "path" || !root.multiple)
                bridge.setOption(root.optId, paths[0])
            else
                bridge.setOption(root.optId, paths.join(","))
        }
    }

    // --- Slider ---
    FieldSlider {
        visible: root.type === "slider"
        fieldValue: root.value
        fieldMinimum: root.minimum
        fieldMaximum: root.maximum
        fieldStep: root.step
        onValueChanged: function(v) { bridge.setOption(root.optId, v) }
    }

    // --- Switch (bool) ---
    FieldBool {
        visible: root.type === "bool"
        fieldValue: root.value
        onToggledValue: function(v) { bridge.setOption(root.optId, v ? "1" : "0") }
    }

    // --- Choice (combobox) ---
    FieldChoice {
        visible: root.type === "choice"
        fieldChoices: root.choices
        fieldValue: root.value
        onChoiceSelected: function(v) { bridge.setOption(root.optId, v) }
    }

    // --- Multi (checkboxes) ---
    FieldMulti {
        visible: root.type === "multi"
        fieldChoices: root.choices
        fieldValue: root.value
        onSelectionChanged: function(v) { bridge.setOption(root.optId, v) }
    }

    // --- Paragraph (texto só leitura) ---
    Label {
        visible: root.type === "paragraph"
        text: root.label
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }

    // --- Link ---
    Label {
        id: linkLabel
        visible: root.type === "link"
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

    // --- Ajuda ---
    Label {
        text: root.help
        visible: text !== "" && !root.isDisplay
        opacity: 0.65
        font.pixelSize: theme.smallFont
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }

    // --- Erro ---
    Label {
        Layout.fillWidth: true
        visible: root.error !== ""
        text: root.error
        color: theme.error
        font.pixelSize: theme.smallFont
        wrapMode: Text.WordWrap
    }
}
