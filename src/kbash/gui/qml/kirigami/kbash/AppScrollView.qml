// Fachada de área rolável — Kirigami.
// `ScrollView` do QtQuick.Controls com o estilo Breeze.
// Sem política de Layout embutida: quem usa decide.
import QtQuick
import QtQuick.Controls

ScrollView {
    id: control

    clip: true
    ScrollBar.vertical.policy: ScrollBar.AsNeeded
}
