# =============================================================
#  hw.py －－ 硬體共用模組（上傳到 D1 mini）
#  按鈕、LED、蜂鳴器，以及「記錄一次敲擊節奏」的函式
# =============================================================
from machine import Pin, PWM
import time
import config as C

tap = Pin(C.TAP_PIN, Pin.IN, Pin.PULL_UP)     # 沒按 = 1，按下 = 0
mode = Pin(C.MODE_PIN, Pin.IN, Pin.PULL_UP)
led = Pin(C.LED_PIN, Pin.OUT)
led.value(1)                                  # 內建 LED：1 = 熄滅
buzzer = PWM(Pin(C.BUZZER_PIN), freq=C.ALARM_FREQ, duty=0)


def tone(freq, ms):
    """無源蜂鳴器要用 PWM 方波才會響；duty 512 = 50%"""
    buzzer.freq(freq)
    buzzer.duty(512)
    time.sleep_ms(ms)
    buzzer.duty(0)


def alarm(ms):
    """警報：高低音交替，持續 ms 毫秒"""
    end = time.ticks_add(time.ticks_ms(), ms)
    while time.ticks_diff(end, time.ticks_ms()) > 0:
        tone(C.ALARM_FREQ, 120)
        tone(C.ALARM_FREQ * 6 // 10, 120)


def blink(times=1, ms=150):
    for _ in range(times):
        led.value(0)
        time.sleep_ms(ms)
        led.value(1)
        time.sleep_ms(ms)


def _wait(pin, level, timeout_ms=None):
    """等 pin 變成 level。回傳變化當下的 ticks_ms；逾時回傳 None"""
    start = time.ticks_ms()
    while pin.value() != level:
        if timeout_ms is not None and time.ticks_diff(time.ticks_ms(), start) > timeout_ms:
            return None
        time.sleep_ms(1)
    t = time.ticks_ms()
    time.sleep_ms(C.DEBOUNCE_MS)              # 防彈跳：忽略接觸瞬間的抖動
    return t


def record_rhythm():
    """
    等使用者敲 N_TAPS 下，回傳 9 個特徵（單位：秒）：
        [按1, 間1, 按2, 間2, 按3, 間3, 按4, 間4, 按5]
    特殊回傳值：
        'MODE'      等第一下時按了功能鍵
        ('SHORT',k) 只敲了 k 下就停（下數不對，不必用 AI 判斷）
    """
    # 等第一下（同時檢查功能鍵）
    while tap.value() == 1:
        if mode.value() == 0:
            _wait(mode, 1)
            return 'MODE'
        time.sleep_ms(1)
    t_down = time.ticks_ms()
    time.sleep_ms(C.DEBOUNCE_MS)
    led.value(0)

    feats = []
    taps = 0
    while True:
        t_up = _wait(tap, 1)                         # 等放開
        led.value(1)
        feats.append(time.ticks_diff(t_up, t_down) / 1000)   # 按住時間
        taps += 1
        if taps == C.N_TAPS:
            return feats
        t_next = _wait(tap, 0, C.END_GAP_MS)         # 等下一次按下
        if t_next is None:
            return ('SHORT', taps)
        led.value(0)
        feats.append(time.ticks_diff(t_next, t_up) / 1000)   # 間隔時間
        t_down = t_next
