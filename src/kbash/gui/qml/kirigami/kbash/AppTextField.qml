// Fachada de campo de texto — Kirigami.
// Sem Kirigami.TextField (não existe): QtQuick.Controls com estilo Breeze.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

TextField {
    id: control
    selectByMouse: true
    Layout.fillWidth: true
}
