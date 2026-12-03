import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    Kirigami.FormLayout {
        QQC2.ComboBox {
            Kirigami.FormData.label: "Режим:"
            model: ["Выключено", "Squash & Stretch", "Inertia / Lag"]
            currentIndex: kcm.configValue("Mode")
            onActivated: kcm.setConfigValue("Mode", currentIndex)
        }
    }
}
