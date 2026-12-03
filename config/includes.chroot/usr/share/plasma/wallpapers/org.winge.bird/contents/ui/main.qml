import QtQuick
import org.kde.plasma.plasmoid

// Живые обои Winge: птица дышит, крылья следят за курсором,
// а за кончик крыла можно потянуть — после отпускания крыло упруго возвращается.
WallpaperItem {
    id: root

    Rectangle { anchors.fill: parent; color: "black" }

    Item {
        id: stage
        // исходные слои 1536x1024; опорные точки плеч в их координатах
        readonly property real k: Math.min(root.width / 1536, root.height / 1024) * 0.96
        width: 1536 * k; height: 1024 * k
        anchors.centerIn: parent

        property real breath: 0
        SequentialAnimation on breath {
            loops: Animation.Infinite
            NumberAnimation { to: 1; duration: 2600; easing.type: Easing.InOutSine }
            NumberAnimation { to: 0; duration: 2600; easing.type: Easing.InOutSine }
        }

        // цели (задаются мышью), реальные значения идут через пружину
        property real tgtAngL: 0; property real tgtAngR: 0
        property real tgtStrL: 1; property real tgtStrR: 1
        property real angL: tgtAngL; property real angR: tgtAngR
        property real strL: tgtStrL; property real strR: tgtStrR
        Behavior on angL { SpringAnimation { spring: 2.4; damping: 0.14; mass: 1 } }
        Behavior on angR { SpringAnimation { spring: 2.4; damping: 0.14; mass: 1 } }
        Behavior on strL { SpringAnimation { spring: 2.4; damping: 0.14 } }
        Behavior on strR { SpringAnimation { spring: 2.4; damping: 0.14 } }

        // свечение
        Rectangle {
            anchors.centerIn: parent
            width: parent.width * 0.9; height: parent.height * 0.8; radius: width / 2
            color: "transparent"
            opacity: 0.10 + 0.05 * stage.breath
        }

        Image {
            id: wl
            source: "../images/wing_left.png"; width: stage.width; height: stage.height; smooth: true
            transform: [
                Scale { origin.x: 700 * stage.k; origin.y: 345 * stage.k; xScale: stage.strL; yScale: 0.5 + 0.5 * stage.strL },
                Rotation { origin.x: 700 * stage.k; origin.y: 345 * stage.k;
                           angle: stage.angL - 1.6 * stage.breath }
            ]
        }
        Image {
            id: wr
            source: "../images/wing_right.png"; width: stage.width; height: stage.height; smooth: true
            transform: [
                Scale { origin.x: 840 * stage.k; origin.y: 345 * stage.k; xScale: stage.strR; yScale: 0.5 + 0.5 * stage.strR },
                Rotation { origin.x: 840 * stage.k; origin.y: 345 * stage.k;
                           angle: stage.angR + 1.6 * stage.breath }
            ]
        }
        Image {
            id: body
            source: "../images/body.png"; width: stage.width; height: stage.height; smooth: true
            y: -4 * stage.breath
        }
    }

    MouseArea {
        id: ma
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        property bool dragging: false
        property bool dragLeft: true

        function local(mx, my) { return Qt.point(mx - stage.x, my - stage.y) }

        onPressed: (m) => {
            var p = local(m.x, m.y)
            dragLeft = p.x < stage.width / 2
            dragging = true
            m.accepted = true
        }
        onReleased: { dragging = false; stage.tgtAngL = 0; stage.tgtAngR = 0; stage.tgtStrL = 1; stage.tgtStrR = 1 }
        onPositionChanged: (m) => {
            var p = local(m.x, m.y)
            var k = stage.k
            if (dragging) {
                var px = (dragLeft ? 700 : 840) * k, py = 345 * k
                var vx = p.x - px, vy = p.y - py
                // исходный вектор от плеча к середине крыла
                var rx = dragLeft ? -1 : 1, ry = -0.18
                var rl = Math.sqrt(rx*rx + ry*ry); rx/=rl; ry/=rl
                var len = Math.sqrt(vx*vx + vy*vy)
                var ang = Math.atan2(vx*ry - vy*rx, vx*rx + vy*ry) * 180 / Math.PI  // + по часовой
                ang = Math.max(-40, Math.min(40, ang))
                var str = Math.max(0.8, Math.min(1.45, len / (600 * k)))
                if (dragLeft) { stage.tgtAngL = ang; stage.tgtStrL = str }
                else          { stage.tgtAngR = ang; stage.tgtStrR = str }
            } else {
                // лёгкое слежение за курсором
                var ny = (p.y / stage.height - 0.5)
                stage.tgtAngL = -ny * 6; stage.tgtAngR = ny * 6
            }
        }
        onExited: if (!dragging) { stage.tgtAngL = 0; stage.tgtAngR = 0 }
    }
}
