/* Winge Motion — «живые» окна при перетаскивании.
 *  Mode 1: Squash & Stretch — окно вытягивается по движению и «сплющивается» при остановке.
 *  Mode 2: Inertia / Lag    — окно отстаёт от курсора и по инерции доезжает после отпускания.
 *  Wobbly (резиновое) — встроенный эффект KWin «Wobbly Windows», переключается в Winge Control.
 */
"use strict";

var mode = 1, strength = 0.5, friction = 0.5;
var state = {};   // по окнам: предыдущая позиция, время, анимации

function readCfg() {
    mode = effect.readConfig("Mode", 1);
    strength = effect.readConfig("Strength", 50) / 100.0;
    friction = effect.readConfig("Friction", 50) / 100.0;
}
readCfg();

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function cancelAnim(st) {
    if (st && st.ids) { cancel(st.ids); st.ids = null; }
}

effects.windowStartUserMovedResized.connect(function (w) {
    if (mode === 0 || !w.normalWindow) return;
    state[w.windowId] = { x: w.geometry.x, y: w.geometry.y, t: Date.now(), vx: 0, vy: 0, sx: 1, sy: 1, ox: 0, oy: 0, ids: null };
});

effects.windowStepUserMovedResized.connect(function (w, geo) {
    var st = state[w.windowId];
    if (!st || mode === 0 || !w.move) return;
    var now = Date.now(), dt = Math.max(1, now - st.t);
    var vx = (geo.x - st.x) / dt, vy = (geo.y - st.y) / dt;      // px/мс
    // сглаживаем скорость
    st.vx = st.vx * 0.6 + vx * 0.4; st.vy = st.vy * 0.6 + vy * 0.4;
    st.x = geo.x; st.y = geo.y; st.t = now;
    cancelAnim(st);
    var anims;
    if (mode === 1) {
        var k = 0.35 * strength + 0.05;
        var sx = 1 + clamp(Math.abs(st.vx) * k, 0, 0.22) - clamp(Math.abs(st.vy) * k * 0.5, 0, 0.10);
        var sy = 1 + clamp(Math.abs(st.vy) * k, 0, 0.22) - clamp(Math.abs(st.vx) * k * 0.5, 0, 0.10);
        st.sx = sx; st.sy = sy;
        anims = [{ type: Effect.Scale, to: { value1: sx, value2: sy }, duration: 1 }];
    } else {
        var lag = 55 * (0.4 + strength);                         // px на (px/мс)
        st.ox = clamp(-st.vx * lag, -90, 90); st.oy = clamp(-st.vy * lag, -90, 90);
        anims = [{ type: Effect.Translation, to: { value1: st.ox, value2: st.oy }, duration: 1 }];
    }
    st.ids = set({ window: w, duration: 1, animations: anims });
});

effects.windowFinishUserMovedResized.connect(function (w) {
    var st = state[w.windowId];
    if (!st || mode === 0) return;
    cancelAnim(st);
    var dur = 420 + 500 * (1 - friction);
    if (mode === 1) {
        animate({ window: w, duration: dur, animations: [{
            type: Effect.Scale, from: { value1: st.sx, value2: st.sy }, to: { value1: 1, value2: 1 },
            curve: QEasingCurve.OutElastic }] });
    } else {
        // по инерции «догоняет» с небольшим проскоком
        animate({ window: w, duration: dur, animations: [{
            type: Effect.Translation, from: { value1: st.ox, value2: st.oy }, to: { value1: 0, value2: 0 },
            curve: QEasingCurve.OutBack }] });
    }
    delete state[w.windowId];
});

effect.configChanged.connect(readCfg);
