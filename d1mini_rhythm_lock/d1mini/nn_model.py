# =============================================================
#  nn_model.py －－ 在 D1 mini 上執行的神經網路（只做預測）
#  權重由電腦端 pc/train_model.py 產生（model_params.py）
#  架構：9 個時間特徵 → 正規化 → Dense(8, tanh) → Dense(1, sigmoid)
#  輸出：0~1 之間，代表「這次是主人在敲」的機率
# =============================================================
import math
import model_params as P


def _tanh(s):
    if s > 20:
        return 1.0
    if s < -20:
        return -1.0
    return 1.0 - 2.0 / (math.exp(2.0 * s) + 1.0)


def _sigmoid(s):
    if s < -30:
        return 0.0
    return 1.0 / (1.0 + math.exp(-s))


def _dense(x, W, b, act):
    """全連接層：y_j = act( Σ x_i × W[i][j] + b_j )"""
    out = []
    for j in range(len(b)):
        s = b[j]
        for i in range(len(x)):
            s += x[i] * W[i][j]
        out.append(_tanh(s) if act == 'tanh' else _sigmoid(s))
    return out


def predict(feats):
    """feats：9 個時間（秒）。回傳主人機率 0~1"""
    # 1. 正規化：每個特徵用訓練資料的最小/最大值縮放到 0~1
    x = [(feats[i] - P.X_MIN[i]) / (P.X_MAX[i] - P.X_MIN[i]) for i in range(len(feats))]
    # 2. 隱藏層 tanh，輸出層 sigmoid
    n = len(P.LAYERS)
    for k in range(n):
        W, b = P.LAYERS[k]
        x = _dense(x, W, b, 'tanh' if k < n - 1 else 'sigmoid')
    return x[0]
