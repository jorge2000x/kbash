// Exibição de imagem ou ícone.
// Uso: image { source = "/caminho/img.png" } ou image { icon = "nome-icone" }
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: root

    property string source: ""
    property string iconName: ""

    implicitWidth: root.source !== "" ? image.implicitWidth : Kirigami.Units.iconSizes.huge
    implicitHeight: root.source !== "" ? image.implicitHeight : Kirigami.Units.iconSizes.huge
    Layout.fillWidth: true

    Image {
        id: image
        anchors.centerIn: parent
        source: root.source !== "" ? root.source : ""
        visible: root.source !== ""
        fillMode: Image.PreserveAspectFit
        asynchronous: true
    }

    Kirigami.Icon {
        anchors.centerIn: parent
        source: root.iconName
        visible: root.iconName !== "" && root.source === ""
        width: Kirigami.Units.iconSizes.huge
        height: Kirigami.Units.iconSizes.huge
    }
}
