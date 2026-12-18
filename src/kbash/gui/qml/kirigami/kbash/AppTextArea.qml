// Fachada de área de texto — FocusScope com TextEdit interno.
// FocusScope propaga activeFocus corretamente para o TextEdit interno.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

FocusScope {
    id: root

    property alias text: edit.text
    property alias placeholderText: placeholder.text
    property alias wrapMode: edit.wrapMode
    property alias selectByMouse: edit.selectByMouse
    property alias font: edit.font

    implicitWidth: 200
    implicitHeight: 120
    focus: true

    Rectangle {
        anchors.fill: parent
        radius: theme.cornerRadius
        color: theme.base
        border.width: 1
        border.color: edit.activeFocus ? theme.accent : theme.hairline(theme.text)
    }

    ScrollView {
        id: scroll
        anchors.fill: parent
        anchors.margins: 1
        clip: true
        ScrollBar.vertical.policy: ScrollBar.AsNeeded

        TextEdit {
            id: edit
            width: scroll.availableWidth
            height: Math.max(scroll.availableHeight, implicitHeight)
            padding: theme.smallSpacing
            wrapMode: TextEdit.WordWrap
            selectByMouse: true
            color: theme.text
            activeFocusOnTab: true
            Accessible.role: Accessible.EditableText
            Accessible.name: placeholderText !== "" ? placeholderText : qsTr("Texto")
        }
    }

    Label {
        id: placeholder
        anchors.fill: parent
        anchors.margins: 1 + theme.smallSpacing
        visible: edit.text === ""
        opacity: 0.5
        wrapMode: TextEdit.WordWrap
        verticalAlignment: Text.AlignTop
        Accessible.ignored: true
    }
}
