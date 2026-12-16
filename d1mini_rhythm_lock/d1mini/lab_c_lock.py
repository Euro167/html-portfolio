# =============================================================
#  LAB C：AI 敲擊節奏密碼鎖（在 D1 mini 上執行）
#  -------------------------------------------------------------
#  1. 等使用者用敲擊鍵敲 5 下，記錄 9 個時間特徵
#  2. 神經網路（在 D1 mini 上）算出「是主人」的機率
#  3. 機率 ≥ THRESHOLD → 通過：LED 亮 1 秒，安靜不響
#     機率 <  THRESHOLD → 不像主人：蜂鳴器警報 3 秒
#     下數不對（少於 5 下）→ 直接警報，不必用 AI
#  Shell 會印出「LOG,第幾次,機率,結果,推論時間us」，可複製成測試紀錄。
#  想不接電腦也能自動執行：另存到 D1 mini 並命名為 main.py。
# =============================================================
import time
import hw
import config as C
import nn_model

print('=== AI 敲擊節奏密碼鎖 啟動（門檻 {}）==='.format(C.THRESHOLD))
print('請用敲擊鍵敲出密碼節奏（{} 下）'.format(C.N_TAPS))
print('LOG,no,prob,result,infer_us')
hw.blink(2, 100)                              # 開機閃 2 下表示準備好

try:
    max_trials = int(MAX_TRIALS)      # 用指令執行時可設定測幾次就停（見 HANDOFF.md）
except NameError:
    max_trials = None                 # 一般執行：一直跑，按 Thonny 的 STOP 停止

no = 0
while max_trials is None or no < max_trials:
    r = hw.record_rhythm()
    if r == 'MODE':                           # 密碼鎖模式下功能鍵不用，忽略
        continue
    no += 1

    if isinstance(r, tuple):                  # 只敲了幾下就停
        print('LOG,{},-,SHORT,-'.format(no))
        print('  下數不對（{} 下）→ 警報'.format(r[1]))
        hw.alarm(C.ALARM_MS)
        continue

    t0 = time.ticks_us()
    p = nn_model.predict(r)                   # ← AI 判斷
    dt = time.ticks_diff(time.ticks_us(), t0)

    if p >= C.THRESHOLD:
        print('LOG,{},{:.3f},PASS,{}'.format(no, p, dt))
        print('  像主人（機率 {:.0f}%）→ 通過'.format(p * 100))
        hw.led.value(0)                       # 通過：LED 亮 1 秒
        time.sleep_ms(1000)
        hw.led.value(1)
    else:
        print('LOG,{},{:.3f},ALARM,{}'.format(no, p, dt))
        print('  不像主人（機率 {:.0f}%）→ 警報！'.format(p * 100))
        hw.alarm(C.ALARM_MS)

print('已完成 {} 次測試，結束'.format(no))
