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
        onMoved: {
            // Arredonda conforme a precisão do stepSize para evitar ruído de float.
            var step = root.fieldStep !== "" ? Number(root.fieldStep) : 1
            var decimals = (step > 0 && step < 1 && isFinite(step))
                ? Math.ceil(-Math.log(step) / Math.LN10) : 0
            var factor = Math.pow(10, decimals)
            root.valueChanged(String(Math.round(value * factor) / factor))
        }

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
