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
    property bool fieldSecretVisible: false  // toggle do botão de olho
    property string fieldPlaceholder: ""
    property bool fieldMultiline: false
    property bool fieldReadonly: false
    property string fieldMode: ""  // input_file: open|save|folder
    property bool showBrowseButton: false  // para path/file: botão inline
    property string fieldMinimum: ""
    property string fieldMaximum: ""
    property string fieldStep: ""

    signal textEdited(string text)
    signal browseRequested()

    Layout.fillWidth: true
    implicitHeight: textField.visible ? textField.implicitHeight
                      : spinBox.visible ? spinBox.implicitHeight
                      : textArea.implicitHeight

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
            visible: root.fieldType !== "number"
            readOnly: root.fieldReadonly
            placeholderText: root.fieldPlaceholder
            echoMode: root.fieldSecret && !root.fieldSecretVisible ? TextInput.Password : TextInput.Normal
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

        SpinBox {
            id: spinBox
            Layout.fillWidth: true
            visible: root.fieldType === "number"
            from: root.fieldMinimum !== "" ? Number(root.fieldMinimum) : -2147483648
            to: root.fieldMaximum !== "" ? Number(root.fieldMaximum) : 2147483647
            stepSize: root.fieldStep !== "" ? Number(root.fieldStep) : 1
            editable: !root.fieldReadonly
            value: root.fieldValue !== "" ? Number(root.fieldValue) : from
            onValueModified: root.textEdited(String(value))

            function sync() {
                if (!activeFocus && root.fieldValue !== "")
                    value = Number(root.fieldValue)
            }
            Component.onCompleted: sync()
            Connections {
                target: root
                function onFieldValueChanged() { spinBox.sync() }
            }
        }

        AppButton {
            visible: root.showBrowseButton
            text: qsTr("Procurar…")
            variant: "default"
            onClicked: root.browseRequested()
        }

        AppButton {
            visible: root.fieldSecret
            text: root.fieldSecretVisible ? qsTr("Ocultar") : qsTr("Mostrar")
            variant: "flat"
            iconGlyph: root.fieldSecretVisible ? "view-restore" : "view-reveal"
            onClicked: root.fieldSecretVisible = !root.fieldSecretVisible
        }
    }

    // Área de texto multilinha
    AppTextArea {
        id: textArea
        visible: root.fieldMultiline
        anchors.left: parent.left
        anchors.right: parent.right
        height: 120
        readOnly: root.fieldReadonly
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
