// Campo slider (número com faixa).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root

    property string fieldValue: ""
    property string fieldMinimum: ""
    property string fieldMaximum: ""
    property string fieldStep: ""

    signal valueChanged(string value)

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    AppSlider {
        id: slider
        Layout.fillWidth: true
        from: root.fieldMinimum !== "" ? Number(root.fieldMinimum) : 0
        to: root.fieldMaximum !== "" ? Number(root.fieldMaximum) : 100
        stepSize: root.fieldStep !== "" ? Number(root.fieldStep) : 1
        onMoved: root.valueChanged(String(value))

        function sync() {
            if (!pressed) {
                var at = root.fieldValue === undefined || root.fieldValue === null || root.fieldValue === ""
                    ? slider.from : Number(root.fieldValue)
                slider.value = at
            }
        }
        Component.onCompleted: sync()
        Connections {
            target: root
            function onFieldValueChanged() { slider.sync() }
        }
    }

    Label {
        text: String(Math.round(slider.value * 100) / 100)
        font.pixelSize: theme.smallFont
        opacity: 0.7
        Layout.minimumWidth: 48
        horizontalAlignment: Text.AlignRight
    }
}
