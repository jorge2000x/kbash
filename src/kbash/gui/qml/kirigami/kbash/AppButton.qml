// Fachada de botão — Kirigami.
// Button nativo: quem pinta é o estilo Breeze (ícone + texto).
// variant: "default" | "primary" | "danger" | "flat".
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

Button {
    id: control

    property string variant: "default"
    property string iconGlyph: ""
    property string tooltipText: ""

    highlighted: variant === "primary" || variant === "danger"
    flat: variant === "flat"
    focusPolicy: Qt.StrongFocus

    icon.name: control.iconGlyph

    // Para "danger", ajusta a paleta em vez de substituir contentItem
    palette {
        buttonText: control.variant === "danger" ? Kirigami.Theme.negativeTextColor
                    : control.palette.buttonText
    }

    // Tooltip
    ToolTip.visible: hovered && control.tooltipText !== ""
    ToolTip.text: control.tooltipText
}
