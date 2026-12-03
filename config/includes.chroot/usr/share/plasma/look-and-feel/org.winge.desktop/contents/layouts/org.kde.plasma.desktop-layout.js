// Раскладка Winge OS: две плавающие панели из жидкого стекла.
// 1) по центру снизу: «Пуск» + запущенные приложения (панель сжимается по содержимому)
// 2) справа снизу: трей (сеть, звук, язык, уведомления) + часы

var desk = desktops()[0];
desk.wallpaperPlugin = "org.winge.bird";
desk.currentConfigGroup = ["General"];

// ---- панель приложений ----
var dock = new Panel;
dock.location = "bottom";
dock.height = 50;
dock.floating = true;
dock.alignment = "center";
dock.lengthMode = "fit";
dock.hiding = "none";
dock.addWidget("org.kde.plasma.kickoff");
var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:winge-browser.desktop",
    "applications:steam.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:winge-control.desktop"
]);
tasks.writeConfig("iconSpacing", 1);

// ---- панель трея ----
var tray = new Panel;
tray.location = "bottom";
tray.height = 50;
tray.floating = true;
tray.alignment = "right";
tray.lengthMode = "fit";
tray.hiding = "none";
tray.addWidget("org.kde.plasma.systemtray");
tray.addWidget("org.kde.plasma.digitalclock");
tray.addWidget("org.kde.plasma.showdesktop");
