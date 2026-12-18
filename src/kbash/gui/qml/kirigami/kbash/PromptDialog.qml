// Diálogo de prompt do protocolo Kirigami.
// Entradas via QtQuick.Controls (sem TextField/CheckBox no Kirigami).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

AppDialog {
    id: root

    property string requestId: ""
    property string kind: ""
    property string promptText: ""
    property string promptLabel: ""
    property var promptDefault: ""
    property var promptChoices: []
    property bool promptMulti: false
    property bool promptSecret: false
    property string promptMin: ""
    property string promptMax: ""
    property string promptAcceptText: ""
    property string promptRejectText: ""
    property bool promptDanger: false
    property var selected: (promptChoices && promptChoices.length > 0) ? promptChoices[0] : ""
    property var selectedList: []

    readonly property bool isConfirm: kind === "confirm"
    readonly property bool isForm: kind === "form"

    // Ícone semântico baseado no tipo
    iconName: kind === "confirm" ? (promptDanger ? "dialog-warning" : "dialog-question")
              : kind === "form" ? "dialog-information"
              : ""

    // Para confirm: textos customizados e modo danger
    acceptText: isConfirm && promptAcceptText !== "" ? promptAcceptText : qsTr("OK")
    rejectText: isConfirm && promptRejectText !== "" ? promptRejectText : qsTr("Cancelar")
    acceptVariant: isConfirm && promptDanger ? "danger" : "primary"

    // Para form: renderiza os campos do formulário
    Repeater {
        model: root.isForm ? root.promptChoices : []
        visible: root.isForm

        delegate: OptionField {
            required property var modelData
            optId: modelData.bind
            type: modelData.kind === "input" ? "string" : modelData.kind
            label: modelData.label
            value: root.formValues[modelData.bind] || modelData.default || ""
            Layout.fillWidth: true
            onValueChanged: root.formValues[modelData.bind] = value
        }
    }

    property var formValues: ({})
    property var result: []

    // erro da resposta number/date/time, na mesma regra do terminal (bridge.validateAnswer)
    property string fieldError: ""

    function fieldText(): string {
        var t = ""
        if (kind === "number") t = numberField.text
        else if (kind === "date") t = dateField.text
        else if (kind === "time") t = timeField.text
        // Normaliza literais da máscara: "--" → "", ":" → ""
        if (kind === "date" && t === "--") t = ""
        if (kind === "time" && t === ":") t = ""
        return t
    }

    // o aceite só fecha o diálogo se a resposta for válida: o terminal recusaria o mesmo valor
    beforeAccept: function () {
        if (kind !== "number" && kind !== "date" && kind !== "time") {
            fieldError = ""
            return true
        }
        fieldError = bridge.validateAnswer(kind, fieldText(), promptMin, promptMax)
        return fieldError === ""
    }

    function tryAccept(): void {
        if (beforeAccept())
            root.accept()
    }
    // informativo: fechar (X ou Esc) é ok, não cancel (como o kdialog --textbox, que só tem OK)
    readonly property bool isTextbox: kind === "textbox"
    // o Lua manda sim/não como booleano: o botão do meio vira o
    // "padrão" (destacado), igual ao hint [S/n] do terminal.
    readonly property bool defaultYes: promptDefault === true

    dialogTitle: isConfirm ? qsTr("Confirmação")
        : isTextbox ? (root.promptLabel !== "" ? root.promptLabel : qsTr("Informação"))
        : qsTr("Resposta necessária")
    message: isConfirm ? promptText : (isTextbox ? "" : promptLabel)

    // "Não" só faz sentido no confirm; nos demais some para não sobrar botão.
    // O textbox fecha pelo OK ou pelo X (resposta vazia, nunca cancel).
    refuseVisible: isConfirm
    refuseText: qsTr("Não")
    acceptVisible: true
    rejectVisible: !isTextbox
    acceptText: isConfirm ? qsTr("Sim") : isTextbox ? qsTr("OK") : qsTr("Confirmar")
    rejectText: qsTr("Cancelar")

    // Footer customizado: adiciona botão Copiar no textbox
    footer: RowLayout {
        spacing: theme.smallSpacing

        Item { Layout.fillWidth: true }

        AppButton {
            visible: root.isTextbox
            text: qsTr("Copiar")
            iconGlyph: "edit-copy"
            variant: "flat"
            onClicked: bridge.copyToClipboard(textboxArea.text)
        }

        AppButton {
            text: root.rejectText
            variant: root.rejectVariant
            visible: root.rejectVisible
            onClicked: root.reject()
        }

        AppButton {
            text: root.refuseText
            variant: root.refuseVariant
            visible: root.refuseVisible
            onClicked: {
                root.refused()
                root.close()
            }
        }

        AppButton {
            text: root.acceptText
            variant: root.acceptVariant
            visible: root.acceptVisible
            onClicked: root.tryAccept()
        }
    }
    acceptVariant: !isConfirm || defaultYes ? "primary" : "default"
    refuseVariant: defaultYes ? "default" : "primary"
    // sem fechamento por Esc/clique fora: só os botões respondem, senão o
    // script fica preso esperando. O textbox é informativo: Esc fecha.
    closePolicy: isTextbox ? Popup.CloseOnEscape : Popup.NoAutoClose
    onRejected: bridge.cancelPrompt(requestId)
    // O "x" do cabeçalho do Kirigami.Dialog fecha sem passar por `rejected`.
    // Sem isto o script ficava esperando resposta até o timeout de 1 h.
    // Flag para evitar resposta dupla quando onAccepted chama root.close().
    property bool _answered: false

    // Respondendo duas vezes não faz mal: o provedor já não tem a pendência.
    // No textbox, fechar é responder vazio (nunca cancel).
    onClosed: {
        if (_answered) return
        _answered = true
        isTextbox ? bridge.answer(requestId, "") : bridge.cancelPrompt(requestId)
    }
    onRefused: {
        if (_answered) return
        _answered = true
        // Responder "não" NÃO é cancelar: o script recebe status "ok" com o
        // valor "no" e segue o seu caminho normal.
        bridge.answer(requestId, false)
    }

    AppTextField {
        id: inputField
        visible: root.kind === "input"
        text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
        echoMode: root.promptSecret ? TextInput.Password : TextInput.Normal
        onAccepted: root.tryAccept()
    }

    AppTextField {
        id: numberField
        onTextEdited: root.fieldError = ""
        visible: root.kind === "number"
        text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
        placeholderText: (root.promptMin !== "" || root.promptMax !== "")
            ? qsTr("entre %1 e %2").arg(root.promptMin || "…").arg(root.promptMax || "…") : ""
        validator: DoubleValidator { locale: "C"; notation: DoubleValidator.StandardNotation }
        onAccepted: root.tryAccept()
    }

    AppTextField {
        id: dateField
        onTextEdited: root.fieldError = ""
        visible: root.kind === "date"
        text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
        placeholderText: qsTr("AAAA-MM-DD")
        inputMask: "0000-00-00"
        onAccepted: root.tryAccept()
    }

    AppTextField {
        id: timeField
        onTextEdited: root.fieldError = ""
        visible: root.kind === "time"
        text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
        placeholderText: qsTr("HH:MM")
        inputMask: "00:00"
        onAccepted: root.tryAccept()
    }

    Label {
        id: fieldErrorLabel
        visible: root.fieldError !== ""
        text: root.fieldError
        color: Kirigami.Theme.negativeTextColor
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
        Accessible.role: Accessible.AlertMessage
        Accessible.name: text
    }

    RowLayout {
        visible: root.kind === "file"
        Layout.fillWidth: true
        spacing: theme.smallSpacing

        AppTextField {
            id: fileField
            Layout.fillWidth: true
            text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
            placeholderText: qsTr("Caminho do arquivo")
            onAccepted: root.tryAccept()
        }
        AppButton {
            text: qsTr("Procurar…")
            variant: "flat"
            // portal XDG: preenche o campo, sem aceitar sozinho
            onClicked: bridge.pickOpenFile("prompt:" + requestId, root.promptLabel, false)
        }
    }

    Connections {
        target: bridge
        enabled: root.visible && root.kind === "file"
        function onFilePicked(token, paths) {
            if (token !== "prompt:" + requestId || paths.length === 0)
                return
            fileField.text = paths[0]
        }
    }

    AppTextArea {
        id: textArea
        visible: root.kind === "text"
        Layout.fillWidth: true
        Layout.preferredHeight: 140
        placeholderText: root.promptLabel
        text: root.promptDefault === undefined || root.promptDefault === null ? "" : String(root.promptDefault)
    }

    AppScrollView {
        visible: root.isTextbox
        Layout.fillWidth: true
        Layout.preferredHeight: 300

        TextEdit {
            id: textboxArea
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.WordWrap
            font.family: "monospace"
            font.pointSize: Kirigami.Theme.defaultFont.pointSize
            color: theme.text
            text: root.promptText
        }
    }

    ColumnLayout {
        visible: root.kind === "choice"
        Layout.fillWidth: true
        spacing: theme.smallSpacing

        ButtonGroup {
            id: choiceGroup
            exclusive: !root.promptMulti
        }

        // escolha única: RadioButton exclusivo; múltipla: CheckBox
        Repeater {
            model: root.promptMulti ? [] : root.promptChoices
            delegate: AppRadioButton {
                text: modelData
                ButtonGroup.group: choiceGroup
                checked: root.selected === modelData
                onToggled: if (checked) root.selected = modelData
            }
        }
        Repeater {
            model: root.promptMulti ? root.promptChoices : []
            delegate: AppCheckBox {
                text: modelData
                checked: root.selectedList.indexOf(modelData) >= 0
                onToggled: {
                    var current = root.selectedList.slice()
                    var at = current.indexOf(modelData)
                    if (at >= 0) current.splice(at, 1); else current.push(modelData)
                    root.selectedList = current
                }
            }
        }
    }

    onOpened: {
        // Limpa erro e texto de prompts anteriores (binding não reavalia
        // quando promptDefault é o mesmo valor). Atribui só ao campo do kind atual.
        _answered = false
        fieldError = ""
        var def = (promptDefault !== undefined && promptDefault !== null) ? String(promptDefault) : ""
        if (kind === "input") inputField.text = def
        else if (kind === "number") numberField.text = def
        else if (kind === "date") dateField.text = def
        else if (kind === "time") timeField.text = def
        else if (kind === "file") fileField.text = def
        else if (kind === "text") textArea.text = def
        if (kind === "choice") {
            if (promptMulti) {
                selectedList = Array.isArray(promptDefault) ? promptDefault.slice() : []
            } else {
                selected = (promptDefault !== undefined && promptDefault !== null && promptDefault !== "")
                    ? promptDefault
                    : (promptChoices.length > 0 ? promptChoices[0] : "")
            }
        }
        if (kind === "input") inputField.forceActiveFocus()
        else if (kind === "number") numberField.forceActiveFocus()
        else if (kind === "date") dateField.forceActiveFocus()
        else if (kind === "time") timeField.forceActiveFocus()
        else if (kind === "file") fileField.forceActiveFocus()
        else if (kind === "text") textArea.forceActiveFocus()
        // confirmação com padrão Não: o foco vai para o Não, para que Enter não
        // confirme uma ação destrutiva por engano (HIG: o padrão é o botão focado)
        else if (isConfirm && !defaultYes) refuseFocusItem.forceActiveFocus()
        // teclado: Enter aceita; sem foco inicial só o mouse responde
        else defaultButton.forceActiveFocus()
    }

    onAccepted: {
        _answered = true
        if (kind === "confirm")
            bridge.answer(requestId, true)
        else if (kind === "form") {
            var values = []
            for (var i = 0; i < root.promptChoices.length; i++) {
                var bind = root.promptChoices[i].bind
                values.push(root.formValues[bind] || "")
            }
            bridge.answer(requestId, values)
        }
        else if (kind === "choice")
            bridge.answer(requestId, promptMulti ? selectedList : selected)
        else if (kind === "number")
            bridge.answer(requestId, root.fieldText())
        else if (kind === "date")
            bridge.answer(requestId, root.fieldText())
        else if (kind === "time")
            bridge.answer(requestId, root.fieldText())
        else if (kind === "file")
            bridge.answer(requestId, fileField.text)
        else if (kind === "text")
            bridge.answer(requestId, textArea.text)
        else if (kind === "textbox")
            bridge.answer(requestId, "")
        else
            bridge.answer(requestId, inputField.text)
        root.close()
    }
}
