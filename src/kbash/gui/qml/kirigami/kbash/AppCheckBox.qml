// Fachada de caixa de seleção — Kirigami.
// `CheckBox` do QtQuick.Controls. Cores via Kirigami.Theme (funciona com
// qualquer estilo QQC2, não só Breeze — remove a dependencia estática de
// `org.kde.breeze.impl` que quebrava quando o Breeze não estava disponível).
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

CheckBox {
    id: control

    focusPolicy: Qt.StrongFocus

    // indicator padrão do QQC2; as cores vêm do estilo ativo.
    // Para customizar cores sem depender do Breeze, sobrescreva `indicator`
    // no chamador se necessário.
}
