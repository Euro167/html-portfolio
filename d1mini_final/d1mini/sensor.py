# =============================================================
#  sensor.py －－ 熱敏電阻讀值模組（上傳到 D1 mini）
#  線路：3.3V → 16kΩ 電阻 → A0 ← NTC 熱敏電阻 → GND
#  溫度越高 → NTC 電阻越小 → A0 分到的電壓越低 → ADC 值越小
# =============================================================
from machine import ADC
import time

_adc = ADC(0)          # D1 mini 只有 A0 有 ADC 功能


def read_raw():
    """讀一次 ADC 原始值（0~1024）"""
    return _adc.read()


def read_avg(n=20, gap_ms=10):
    """連續讀 n 次取平均，降低雜訊浮動。回傳 float。"""
    total = 0
    for _ in range(n):
        total += _adc.read()
        time.sleep_ms(gap_ms)
    return total / n
