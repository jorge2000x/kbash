// Fachada de botão — Kirigami.
// Button nativo, sem background/contentItem próprios: quem pinta é o
// estilo Breeze. variant: "default" | "primary" | "danger" | "flat".
// "danger" usa cores negativas do tema para indicar ação destrutiva.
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

    // Tooltip
    ToolTip.visible: hovered && control.tooltipText !== ""
    ToolTip.text: control.tooltipText

    contentItem: Text {
        text: control.text
        font: control.font
        color: control.variant === "danger" ? Kirigami.Theme.negativeTextColor
            : control.palette.buttonText
        elide: Text.ElideRight
        visible: control.text !== ""
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        opacity: control.enabled ? 1.0 : 0.3
    }
}
