// Campo de escolha única (combobox).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ComboBox {
    id: root

    property var fieldChoices: []
    property string fieldValue: ""

    signal activated(string value)

    model: fieldChoices
    Layout.fillWidth: true

    // Sync: enquanto o popup está aberto, a escolha é do usuário;
    // fora dele, o modelo manda. Valor vazio = nada selecionado.
    function sync() {
        if (popupVisible)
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
    onActivated: function(idx) { root.activated(fieldChoices[idx]) }
}
