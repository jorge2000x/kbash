// Indicador de etapas (steps) — stepper visual com progresso.
// Uso: steps { "Configurar", "Revisar", "Concluir" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root

    property var steps: []  // ["Etapa 1", "Etapa 2", ...]
    property int currentStep: 0

    signal stepChanged(int index)

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true

    Repeater {
        model: root.steps

        delegate: Item {
            required property var modelData
            required property int index

            Layout.alignment: Qt.AlignVCenter
            Layout.preferredWidth: implicitWidth
            implicitWidth: stepRow.implicitWidth
            implicitHeight: stepRow.implicitHeight

            RowLayout {
                id: stepRow
                spacing: Kirigami.Units.smallSpacing

                Rectangle {
                    width: Kirigami.Units.largeSpacing * 2
                    height: width
                    radius: width / 2
                    color: index <= root.currentStep ? Kirigami.Theme.highlightColor : Kirigami.Theme.disabledTextColor
                    border.color: index === root.currentStep ? Kirigami.Theme.highlightColor : "transparent"
                    border.width: index === root.currentStep ? 2 : 0

                    Label {
                        anchors.centerIn: parent
                        text: index < root.currentStep ? "✓" : (index + 1)
                        color: index <= root.currentStep ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
                        font.pixelSize: theme.smallFont
                        font.bold: index === root.currentStep
                    }
                }

                Label {
                    text: modelData
                    opacity: index <= root.currentStep ? 1.0 : 0.5
                    font.bold: index === root.currentStep
                }

                Kirigami.Separator {
                    visible: index < root.steps.length - 1
                    Layout.preferredWidth: Kirigami.Units.largeSpacing
                    Layout.alignment: Qt.AlignVCenter
                }
            }

            MouseArea {
                anchors.fill: parent
                onClicked: {
                    root.currentStep = index
                    root.stepChanged(index)
                }
            }
        }
    }
}
