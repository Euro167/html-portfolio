# =============================================================
#  test_hw.py －－ 接線測試（在 D1 mini 上執行）
#  1. 蜂鳴器響 0.5 秒
#  2. 接下來 15 秒內，按下或放開按鈕時印出狀態
#     預期：沒按 (1, 1)；按住按鈕 1 → (0, 1)；按住按鈕 2 → (1, 0)
# =============================================================
import time
import hw

print('1) 蜂鳴器測試：應該聽到「嗶」0.5 秒')
hw.tone(1000, 500)

print('2) 按鈕測試（15 秒）：請依序按按鈕 1、按鈕 2')
last = None
seen1 = seen2 = False
end = time.ticks_add(time.ticks_ms(), 15000)
while time.ticks_diff(end, time.ticks_ms()) > 0:
    state = (hw.tap.value(), hw.mode.value())
    if state != last:
        print('   (按鈕1, 按鈕2) =', state)
        last = state
        seen1 = seen1 or state[0] == 0
        seen2 = seen2 or state[1] == 0
    time.sleep_ms(20)

print('結果：按鈕 1', 'OK' if seen1 else '沒偵測到', '／ 按鈕 2', 'OK' if seen2 else '沒偵測到')
if last == (0, 0) or last == (0, 1) or last == (1, 0):
    print('注意：結束時仍有按鈕讀到 0，可能兩腳插在同一排（一直被按著）')
