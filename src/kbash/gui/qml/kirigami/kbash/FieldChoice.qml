// Campo de escolha única — ComboBox (dropdown) ou RadioButtons.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: root

    property var fieldChoices: []
    property string fieldValue: ""
    property string fieldStyle: "dropdown"  // dropdown | radio | segmented

    signal choiceSelected(string value)

    Layout.fillWidth: true
    implicitHeight: loader.implicitHeight

    Loader {
        id: loader
        anchors.left: parent.left
        anchors.right: parent.right
        sourceComponent: {
            if (root.fieldStyle === "radio") return radioComp
            if (root.fieldStyle === "segmented") return segmentedComp
            return dropdownComp
        }
    }

    Component {
        id: dropdownComp
        ComboBox {
            id: combo
            model: root.fieldChoices
            Layout.fillWidth: true

            function sync() {
                if (popup.visible) return
                if (root.fieldValue === undefined || root.fieldValue === null || root.fieldValue === "")
                    currentIndex = -1
                else
                    currentIndex = root.fieldChoices ? root.fieldChoices.indexOf(root.fieldValue) : -1
            }

            Component.onCompleted: sync()
            Connections {
                target: root
                function onFieldValueChanged() { combo.sync() }
            }
            onModelChanged: sync()
            onCountChanged: sync()
            onActivated: function(idx) {
                if (idx >= 0 && idx < root.fieldChoices.length)
                    root.choiceSelected(root.fieldChoices[idx])
            }
        }
    }

    Component {
        id: radioComp
        ColumnLayout {
            spacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.fieldChoices
                delegate: AppRadioButton {
                    text: modelData
                    checked: root.fieldValue === modelData
                    onToggled: if (checked) root.choiceSelected(modelData)
                }
            }
        }
    }

    Component {
        id: segmentedComp
        RowLayout {
            spacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.fieldChoices
                delegate: AppButton {
                    text: modelData
                    variant: root.fieldValue === modelData ? "primary" : "flat"
                    onClicked: root.choiceSelected(modelData)
                }
            }
        }
    }
}
