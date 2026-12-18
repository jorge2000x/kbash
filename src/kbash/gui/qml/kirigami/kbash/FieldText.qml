// Campo de texto: string, path, file, number, date, time, password, text (multilinha).
// Centraliza a lógica de sync valor↔campo que antes estava replicada no OptionField.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: root

    property string fieldType: "string"
    property string fieldValue: ""
    property string fieldPattern: ""
    property string fieldMinlen: ""
    property string fieldMaxlen: ""
    property bool fieldSecret: false
    property string fieldPlaceholder: ""
    property bool fieldMultiline: false
    property bool showBrowseButton: false  // para path/file: botão inline

    signal textEdited(string text)
    signal browseRequested()

    Layout.fillWidth: true
    implicitHeight: textField.visible ? textField.implicitHeight : textArea.implicitHeight

    // Validadores
    DoubleValidator {
        id: numberValidator
        locale: "C"
        notation: DoubleValidator.StandardNotation
    }
    RegularExpressionValidator {
        id: patternValidator
        regularExpression: root.fieldPattern !== "" ? new RegExp("^(?:" + root.fieldPattern + ")$") : null
    }

    // Campo de uma linha (string, path, file, number, date, time, password)
    // Com showBrowseButton: usa RowLayout com botão inline.
    RowLayout {
        visible: !root.fieldMultiline
        anchors.left: parent.left
        anchors.right: parent.right
        spacing: Kirigami.Units.smallSpacing

        AppTextField {
            id: textField
            Layout.fillWidth: true
            placeholderText: root.fieldPlaceholder
            echoMode: root.fieldSecret ? TextInput.Password : TextInput.Normal
            maximumLength: root.fieldMaxlen !== "" ? Number(root.fieldMaxlen) : 32767
            // Máscaras de entrada para date/time
            inputMask: root.fieldType === "date" ? "0000-00-00"
                     : root.fieldType === "time" ? "00:00" : ""
            validator: root.fieldType === "number" ? numberValidator
                     : (root.fieldPattern !== "" ? patternValidator : null)
            onTextEdited: {
                // Normaliza literais da máscara: "--" → "", ":" → ""
                var t = text
                if (root.fieldType === "date" && t === "--") t = ""
                if (root.fieldType === "time" && t === ":") t = ""
                root.textEdited(t)
            }

            function sync() {
                if (!activeFocus)
                    text = root.fieldValue !== undefined && root.fieldValue !== null ? root.fieldValue : ""
            }
            Component.onCompleted: sync()
            Connections {
                target: root
                function onFieldValueChanged() { textField.sync() }
            }
        }

        AppButton {
            visible: root.showBrowseButton
            text: qsTr("Procurar…")
            variant: "default"
            onClicked: root.browseRequested()
        }
    }

    // Área de texto multilinha
    AppTextArea {
        id: textArea
        visible: root.fieldMultiline
        anchors.left: parent.left
        anchors.right: parent.right
        height: 120
        placeholderText: root.fieldPlaceholder
        onTextChanged: if (activeFocus) root.textEdited(text)

        function sync() {
            if (!activeFocus)
                text = root.fieldValue !== undefined && root.fieldValue !== null ? root.fieldValue : ""
        }
        Component.onCompleted: sync()
        Connections {
            target: root
            function onFieldValueChanged() { textArea.sync() }
        }
    }
}
