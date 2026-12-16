# =============================================================
#  nn_model.py －－ 在 D1 mini 上執行的迷你神經網路（只做預測）
#  權重來自電腦端 train_model.py 產生的 model_params.py
#  架構：ADC → 正規化 → Dense(8, tanh) → Dense(8, tanh)
#        → Dense(1, linear) → 反正規化 → 預測溫度 (°C)
#  不需要任何外部函式庫，只用 MicroPython 內建 math。
# =============================================================
import math
import model_params as P


def _tanh(s):
    """tanh 用 exp 自己算，避免部分韌體沒有 math.tanh"""
    if s > 20:                 # 太大時直接回傳，避免 exp 溢位
        return 1.0
    if s < -20:
        return -1.0
    return 1.0 - 2.0 / (math.exp(2.0 * s) + 1.0)


def _dense(x, W, b, act):
    """全連接層：y_j = act( sum_i x_i * W[i][j] + b_j )"""
    out = []
    for j in range(len(b)):
        s = b[j]
        for i in range(len(x)):
            s += x[i] * W[i][j]
        if act == 'tanh':
            s = _tanh(s)
        elif act == 'relu':
            s = s if s > 0 else 0.0
        out.append(s)
    return out


def predict(adc):
    """輸入 ADC 值，回傳預測溫度 (°C)"""
    # 1. 正規化：把 ADC 縮放到 0~1（和訓練時相同）
    x = [(adc - P.X_MIN) / (P.X_MAX - P.X_MIN)]
    # 2. 依序通過每一層
    n = len(P.LAYERS)
    for k in range(n):
        W, b = P.LAYERS[k]
        act = P.ACT if k < n - 1 else 'linear'   # 最後一層不加激活函數
        x = _dense(x, W, b, act)
    # 3. 反正規化：0~1 → 實際溫度
    return x[0] * (P.Y_MAX - P.Y_MIN) + P.Y_MIN
