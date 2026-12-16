# =============================================================
#  make_sample_data.py －－ 產生「模擬」節奏資料（在電腦上執行）
#  ⚠ 不是實測資料！只用來在還沒敲之前，先確認訓練程式能跑。
#  正式成果請用 LAB A 實際敲出來的 data/taps.csv。
#
#  模擬方式：
#    主人：固定節奏「噠 噠 噠 —— 噠長」，每次快慢、長短有小幅誤差
#    同學模仿：看過示範後模仿，整體速度和每一拍的長短偏差較大
# =============================================================
import os
import random

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '..', 'data', 'taps_sample_SIMULATED.csv')

# 主人的節奏（秒）：按1 間1 按2 間2 按3 間3 按4 間4 按5
OWNER = [0.12, 0.18, 0.12, 0.18, 0.12, 0.50, 0.12, 0.20, 0.40]

random.seed(7)


def owner_sample():
    tempo = random.gauss(1.0, 0.06)                      # 整體快慢
    return [max(0.03, v * tempo * random.gauss(1.0, 0.12)) for v in OWNER]


def imitate_sample():
    tempo = random.uniform(0.75, 1.35)                   # 模仿者速度不同
    bias = [random.gauss(1.0, 0.25) for _ in OWNER]      # 每一拍的習慣偏差
    return [max(0.03, v * tempo * b * random.gauss(1.0, 0.12)) for v, b in zip(OWNER, bias)]


rows = [(1, owner_sample()) for _ in range(30)] + [(0, imitate_sample()) for _ in range(30)]
names = ['press1', 'gap1', 'press2', 'gap2', 'press3', 'gap3', 'press4', 'gap4', 'press5']
with open(OUT, 'w', encoding='utf-8') as f:
    f.write('label,' + ','.join(names) + '\n')
    for lab, feats in rows:
        f.write(str(lab) + ',' + ','.join('{:.3f}'.format(x) for x in feats) + '\n')
print('已產生模擬資料：主人 30 筆、模仿者 30 筆 →', os.path.normpath(OUT))
