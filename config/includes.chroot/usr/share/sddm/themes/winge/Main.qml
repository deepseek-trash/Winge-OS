import QtQuick 2.15

// Экран входа Winge OS: чёрный фон, птица, надпись. Один клик по экрану
// (или кнопка внизу) — появляется поле пароля.
Rectangle {
    id: root
    width: 1280; height: 720
    color: "black"
    property bool askPassword: false
    property string errorText: ""

    Image {
        id: bird
        source: "bird.png"
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.askPassword ? parent.height * 0.08 : (parent.height - height) / 2
        height: Math.min(parent.height * 0.62, 540)
        fillMode: Image.PreserveAspectFit
        smooth: true
        Behavior on y { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }
        opacity: 0
        NumberAnimation on opacity { to: 1; duration: 900; running: true }
    }

    MouseArea {
        anchors.fill: parent
        onClicked: { root.askPassword = true; pw.forceActiveFocus() }
    }

    // кнопка «Продолжить» (экранная)
    Rectangle {
        id: startBtn
        visible: !root.askPassword
        width: 200; height: 46; radius: 23
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom; anchors.bottomMargin: 40
        color: ma.containsMouse ? "#38ffffff" : "#22ffffff"
        border.color: "#44ffffff"; border.width: 1
        Text { anchors.centerIn: parent; text: "Продолжить"; color: "white"; font.pixelSize: 17 }
        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true
            onClicked: { root.askPassword = true; pw.forceActiveFocus() } }
        Behavior on color { ColorAnimation { duration: 150 } }
    }

    // вход
    Column {
        visible: root.askPassword
        opacity: root.askPassword ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 500 } }
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom; anchors.bottomMargin: 60
        spacing: 12

        Text { anchors.horizontalCenter: parent.horizontalCenter
               text: userModel.lastUser; color: "#ccffffff"; font.pixelSize: 18 }
        Rectangle {
            width: 300; height: 46; radius: 23
            color: "#22ffffff"; border.color: "#44ffffff"; border.width: 1
            TextInput {
                id: pw
                anchors.fill: parent; anchors.leftMargin: 20; anchors.rightMargin: 20
                verticalAlignment: TextInput.AlignVCenter
                echoMode: TextInput.Password
                color: "white"; font.pixelSize: 18
                focus: true
                onAccepted: sddm.login(userModel.lastUser, pw.text, sessionModel.lastIndex)
            }
        }
        Text { anchors.horizontalCenter: parent.horizontalCenter
               text: root.errorText; color: "#ff9090"; font.pixelSize: 14 }
    }

    Row {
        anchors.right: parent.right; anchors.top: parent.top
        anchors.margins: 24; spacing: 18
        Text { text: "⏻ Выключить"; color: "#aaffffff"; font.pixelSize: 15
               MouseArea { anchors.fill: parent; onClicked: sddm.powerOff() } }
        Text { text: "↻ Перезагрузка"; color: "#aaffffff"; font.pixelSize: 15
               MouseArea { anchors.fill: parent; onClicked: sddm.reboot() } }
    }

    Connections {
        target: sddm
        function onLoginFailed() { root.errorText = "Неверный пароль"; pw.text = ""; pw.forceActiveFocus() }
    }
}
