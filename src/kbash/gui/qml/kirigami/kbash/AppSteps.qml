// Indicador de etapas (steps) — stepper visual.
// Uso: steps { "Configurar", "Revisar", "Concluir" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root

    property var steps: []  // ["Etapa 1", "Etapa 2", ...]
    property int currentStep: 0

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Repeater {
        model: root.steps

        delegate: RowLayout {
            required property var modelData
            required property int index

            Layout.alignment: Qt.AlignVCenter

            Rectangle {
                width: Kirigami.Units.largeSpacing * 2
                height: width
                radius: width / 2
                color: index <= root.currentStep ? Kirigami.Theme.highlightColor : Kirigami.Theme.disabledColor

                Label {
                    anchors.centerIn: parent
                    text: index + 1
                    color: index <= root.currentStep ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
                    font.pixelSize: theme.smallFont
                }
            }

            Label {
                text: modelData
                opacity: index <= root.currentStep ? 1.0 : 0.5
            }

            Kirigami.Separator {
                visible: index < root.steps.length - 1
                Layout.preferredWidth: Kirigami.Units.largeSpacing
                Layout.alignment: Qt.AlignVCenter
            }
        }
    }
}
