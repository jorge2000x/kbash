// Campo de escolha única (combobox).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ComboBox {
    id: root

    property var fieldChoices: []
    property string fieldValue: ""

    // Sinal customizado (não sombreia o `activated(int)` nativo do ComboBox).
    signal choiceSelected(string value)

    model: fieldChoices
    Layout.fillWidth: true

    // Sync: enquanto o popup está aberto, a escolha é do usuário;
    // fora dele, o modelo manda. Valor vazio = nada selecionado.
    function sync() {
        if (popup.visible)
            return
        if (root.fieldValue === undefined || root.fieldValue === null || root.fieldValue === "")
            currentIndex = -1
        else
            currentIndex = fieldChoices ? fieldChoices.indexOf(root.fieldValue) : -1
    }

    Component.onCompleted: sync()
    Connections {
        target: root
        function onFieldValueChanged() { root.sync() }
    }
    onModelChanged: root.sync()
    onCountChanged: root.sync()
    onActivated: function(idx) {
        if (idx >= 0 && idx < fieldChoices.length)
            root.choiceSelected(fieldChoices[idx])
    }
}
