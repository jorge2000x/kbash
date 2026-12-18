// Paleta via Kirigami.Theme(tema claro/escuro do sistema).
//
// Regra: o app NÃO tem paleta própria. As cores saem do Kirigami, que já
// segue o tema do sistema, e o Breeze desenha os controles com a paleta dele.
import QtQuick
import org.kde.kirigami as Kirigami

QtObject {
    id: theme

    readonly property color text: Kirigami.Theme.textColor
    readonly property color base: Kirigami.Theme.backgroundColor
    readonly property color surface: Kirigami.Theme.alternateBackgroundColor
    readonly property color muted: Kirigami.Theme.disabledTextColor

    readonly property color highlight: Kirigami.Theme.highlightColor
    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property color error: Kirigami.Theme.negativeTextColor
    readonly property color success: Kirigami.Theme.positiveTextColor
    readonly property color warn: Kirigami.Theme.neutralTextColor

    // QML color não tem `luminance`. `hslLightness` pode não existir em
    // versões antigas do Qt: usa fallback baseado em componentes RGB.
    readonly property bool isDark: {
        var bg = Kirigami.Theme.backgroundColor
        if (bg.hslLightness !== undefined)
            return bg.hslLightness < 0.5
        var lum = 0.2126 * bg.r + 0.7152 * bg.g + 0.0722 * bg.b
        return lum < 0.5
    }

    // espaçamento e raio do Kirigami
    readonly property int smallSpacing: Math.round(Kirigami.Units.smallSpacing)
    readonly property int largeSpacing: Math.round(Kirigami.Units.largeSpacing)
    readonly property int cornerRadius: Math.round(Kirigami.Units.largeSpacing)
    // segue a fonte do sistema. pixelSize pode ser -1 se fonte em pontos.
    readonly property int smallFont: {
        var f = Kirigami.Theme.defaultFont
        var px = f.pixelSize > 0 ? f.pixelSize : Math.round(f.pointSize * 96 / 72)
        return Math.max(10, Math.round(px * 0.9))
    }

    // Misturas de cor (funcionam nos dois esquemas).
    function faint(base) {
        return Qt.rgba(base.r, base.g, base.b, 0.12)
    }
    function hairline(base) {
        return Qt.rgba(base.r, base.g, base.b, 0.45)
    }
    function mix(a, b, t) {
        return Qt.rgba(a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t, 1)
    }
}
