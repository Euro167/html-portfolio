# =============================================================
#  make_sample_data.py －－ 產生「模擬」訓練資料（在電腦上執行）
#  -------------------------------------------------------------
#  ⚠ 這不是實測資料！只用來在還沒接硬體前測試訓練流程。
#  正式報告請用 LAB A（lab_a_collect.py）實際量到的 data.csv。
#
#  模擬依據：NTC 10kΩ、B 值 3950 的熱敏電阻（常見規格，
#  實際元件請以規格書為準），串聯 16kΩ 接 3.3V，
#  並考慮 D1 mini A0 內建 220k+100k 分壓電阻的負載。
#  ADC 換算：0~3.2V → 0~1024（同課本 LAB12 說明）。
# =============================================================
import math
import os
import random

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '..', 'data', 'temperature_sample_SIMULATED.csv')

R0, B, T0 = 10000.0, 3950.0, 298.15   # NTC 參數（25°C 時 10kΩ）
R_FIXED = 16000.0                     # 課本使用 16kΩ
R_A0 = 320000.0                       # D1 mini A0 板上分壓（220k+100k）
VCC = 3.3


def adc_of(temp_c):
    r_ntc = R0 * math.exp(B * (1 / (temp_c + 273.15) - 1 / T0))
    r_par = r_ntc * R_A0 / (r_ntc + R_A0)      # NTC 與 A0 分壓電阻並聯
    v = VCC * r_par / (R_FIXED + r_par)
    return min(1024.0, v / 3.2 * 1024)


random.seed(42)
rows = []
t = 5.0
while t <= 60.0:
    true_t = t + random.uniform(-0.3, 0.3)            # 參考溫度計判讀誤差
    adc = adc_of(true_t) + random.gauss(0, 1.5)       # ADC 雜訊
    rows.append((round(adc, 1), t))
    t += random.choice([0.5, 1.0, 1.0, 1.5])          # 模擬不等間距蒐集

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('adc,temp_c\n')
    for adc, temp in rows:
        f.write('{},{}\n'.format(adc, temp))

print('已產生', len(rows), '筆模擬資料 →', os.path.normpath(OUT))
for temp in (5, 25, 37, 40, 60):
    print('  {:>4}°C → ADC 約 {:.0f}'.format(temp, adc_of(temp)))
