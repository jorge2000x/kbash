// Fachada de diálogo modal — Kirigami.
// Rodapé via QtQuick.Controls (sem DialogButtonBox no Kirigami).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.Dialog {
    id: root

    property string dialogTitle: qsTr("Confirmar")
    property string message: ""
    property string iconName: ""
    default property alias content: bodyColumn.data
    property alias acceptText: acceptButton.text
    property alias rejectText: rejectButton.text
    property alias refuseText: refuseButton.text
    property bool acceptVisible: true
    property bool rejectVisible: true
    // Terceiro botão, no meio: o "Não" do confirm. Sem ele o diálogo
    // de Sim/Não só tinha "Sim" e "Cancelar", e responder não era impossível.
    property bool refuseVisible: false
    property string acceptVariant: "primary"
    property string rejectVariant: "flat"
    property string refuseVariant: "default"
    // para foco de teclado: Enter confirma (o input já
    // tinha Enter; choice/confirm não tinham nada focado).
    property alias defaultButton: acceptButton
    // gancho: o diálogo pode recusar o aceite pelo botão OK (ex.: validação de prompt);
    // o padrão aceita. Quem sobrescreve devolve false para manter o diálogo aberto.
    property var beforeAccept: function () { return true }
    // foco quando o padrão é recusar (Não): o prompt de confirmação usa
    property alias refuseFocusItem: refuseButton

    // O QML não distingue "recusar" de "rejeitar": quem responde é o Signal.
    signal refused()

    // Enter confirma, Esc cancela (exceto quando explicitamente bloqueado)
    Keys.onReturnPressed: {
        if (root.acceptVisible && root.defaultButton)
            root.defaultButton.clicked()
    }
    Keys.onEscapePressed: {
        if (root.rejectVisible)
            root.reject()
    }

    title: root.dialogTitle
    modal: true
    // o padding padrão do Kirigami.Dialog é 0: sem isto o
    // texto encosta na moldura (o contentItem sobrescrito não
    // herda margem nenhuma)
    padding: Kirigami.Units.largeSpacing
    standardButtons: Kirigami.Dialog.NoButton
    // Math.max: parent estreito (janela < 80px de folga) dava
    // largura negativa e geometria inválida
    width: Math.max(0, Math.min(560, parent ? parent.width - 80 : 560))

    // `ColumnLayout` (QtQuick.Layouts) não tem topPadding/bottomPadding/
    // leftPadding/rightPadding: atribuir essas propriedades é erro de
    // compilação ("Cannot assign to non-existent property") e a janela
    // inteira deixava de carregar. As margens do diálogo vêm do padding
    // próprio do Kirigami.Dialog.
    contentItem: RowLayout {
        spacing: Kirigami.Units.largeSpacing

        AppIcon {
            visible: root.iconName !== ""
            name: root.iconName
            Layout.alignment: Qt.AlignTop
        }

        ColumnLayout {
            spacing: Kirigami.Units.smallSpacing
            Layout.fillWidth: true

            Label {
                text: root.message
                wrapMode: Text.WordWrap
                visible: text !== ""
                Layout.fillWidth: true
            }
            ColumnLayout {
                id: bodyColumn
                spacing: Kirigami.Units.smallSpacing
                Layout.fillWidth: true
            }
        }
    }

    // RowLayout e não DialogButtonBox: o DialogButtonBox reescreve o
    // `highlighted` dos filhos conforme o papel dele, e o botão de default do
    // diálogo (Sim/Não) ficava sem destaque.
    footer: RowLayout {
        visible: root.acceptVisible || root.rejectVisible || root.refuseVisible
        spacing: theme.smallSpacing

        Item { Layout.fillWidth: true }

        AppButton {
            id: rejectButton
            Layout.leftMargin: theme.smallSpacing
            text: root.rejectText
            variant: root.rejectVariant
            visible: root.rejectVisible
            Layout.topMargin: theme.smallSpacing
            Layout.bottomMargin: theme.smallSpacing
            onClicked: root.reject()
        }
        AppButton {
            id: refuseButton
            text: root.refuseText
            variant: root.refuseVariant
            visible: root.refuseVisible
            Layout.topMargin: theme.smallSpacing
            Layout.bottomMargin: theme.smallSpacing
            onClicked: {
                root.refused()
                root.close()
            }
        }
        AppButton {
            id: acceptButton
            text: qsTr("OK")
            variant: root.acceptVariant
            visible: root.acceptVisible
            Layout.topMargin: theme.smallSpacing
            Layout.bottomMargin: theme.smallSpacing
            Layout.rightMargin: theme.smallSpacing
            onClicked: {
                if (root.beforeAccept())
                    root.accept()
            }
        }
    }
}
