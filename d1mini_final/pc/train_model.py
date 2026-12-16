# =============================================================
#  LAB B：在電腦上訓練「ADC → 溫度」迴歸神經網路
#  -------------------------------------------------------------
#  執行環境：Thonny 的「本機 Python 3」即可（不用另外安裝套件）
#     Thonny：工具 / 選項 / 直譯器 → 選「本機 Python 3」→ F5 執行
#  輸入：../data/data.csv（LAB A 量到的資料，欄位 adc,temp_c）
#        若找不到，改用模擬資料 temperature_sample_SIMULATED.csv
#  輸出：../d1mini/model_params.py   ← 上傳到 D1 mini 給 LAB C 使用
#        ../results/training_log.csv  ← 每 100 週期的損失值
#        ../results/test_predictions.csv ← 測試集預測與誤差
#        ../results/metrics.txt       ← 評估摘要
#        ../results/*.png             ← 有安裝 matplotlib 才會畫圖
#
#  模型：1 → Dense(8, tanh) → Dense(8, tanh) → Dense(1, linear)
#  對照組：線性迴歸（直線），用來說明為什麼需要神經網路：
#          熱敏電阻的 ADC 與溫度是「曲線」關係，直線會有明顯誤差。
# =============================================================
import csv
import math
import os
import random
import sys

# ---------- 可調整的超參數 ----------
HIDDEN = [8, 8]        # 每個隱藏層的神經元數量
ACT = 'tanh'           # 隱藏層激活函數：'tanh' 或 'relu'
EPOCHS = 3000          # 訓練週期
LR = 0.01              # 學習率（Adam 最佳化）
TEST_RATIO = 0.2       # 20% 資料保留當測試集（模型訓練時看不到）
SEED = 1               # 固定亂數種子，每次結果相同、方便寫報告

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(BASE, '..'))
DATA_REAL = os.path.join(ROOT, 'data', 'data.csv')
DATA_SIM = os.path.join(ROOT, 'data', 'temperature_sample_SIMULATED.csv')
RESULTS = os.path.join(ROOT, 'results')
MODEL_OUT = os.path.join(ROOT, 'd1mini', 'model_params.py')


# ============ 1. 讀取資料 ============
def load_csv(path):
    xs, ys = [], []
    with open(path, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            xs.append(float(row['adc']))
            ys.append(float(row['temp_c']))
    return xs, ys


if len(sys.argv) > 1:
    data_path = sys.argv[1]
elif os.path.exists(DATA_REAL):
    data_path = DATA_REAL
else:
    data_path = DATA_SIM
SIMULATED = 'SIMULATED' in os.path.basename(data_path)

X, Y = load_csv(data_path)
print('讀取資料：', data_path, '共', len(X), '筆')
if SIMULATED:
    print('⚠ 目前使用的是「模擬資料」，正式成果請改用 LAB A 實測的 data/data.csv')

# ============ 2. 分割訓練 / 測試集 ============
random.seed(SEED)
idx = list(range(len(X)))
random.shuffle(idx)
n_test = max(1, int(len(X) * TEST_RATIO))
test_idx, train_idx = idx[:n_test], idx[n_test:]
Xtr = [X[i] for i in train_idx]
Ytr = [Y[i] for i in train_idx]
Xte = [X[i] for i in test_idx]
Yte = [Y[i] for i in test_idx]

# ============ 3. 正規化到 0~1（只用訓練集的最大最小值） ============
X_MIN, X_MAX = min(Xtr), max(Xtr)
Y_MIN, Y_MAX = min(Ytr), max(Ytr)


def nx(x):
    return (x - X_MIN) / (X_MAX - X_MIN)


def ny(y):
    return (y - Y_MIN) / (Y_MAX - Y_MIN)


def dy(yn):
    return yn * (Y_MAX - Y_MIN) + Y_MIN


# ============ 4. 建立神經網路 ============
sizes = [1] + HIDDEN + [1]
layers = []   # 每層 [W, b]，W[i][j]：第 i 個輸入 → 第 j 個神經元
for k in range(len(sizes) - 1):
    n_in, n_out = sizes[k], sizes[k + 1]
    lim = math.sqrt(6 / (n_in + n_out))          # Xavier 初始化
    W = [[random.uniform(-lim, lim) for _ in range(n_out)] for _ in range(n_in)]
    b = [0.0] * n_out
    layers.append([W, b])


def act(s):
    return math.tanh(s) if ACT == 'tanh' else max(0.0, s)


def act_grad(a):
    """以激活後的輸出 a 計算導數"""
    return 1 - a * a if ACT == 'tanh' else (1.0 if a > 0 else 0.0)


def forward(xn):
    """回傳每一層的輸出（含輸入層），最後一個元素就是預測值"""
    outs = [[xn]]
    a = [xn]
    for k, (W, b) in enumerate(layers):
        z = [b[j] + sum(a[i] * W[i][j] for i in range(len(a))) for j in range(len(b))]
        a = z if k == len(layers) - 1 else [act(v) for v in z]
        outs.append(a)
    return outs


def predict(adc):
    return dy(forward(nx(adc))[-1][0])


# ============ 5. 訓練（反向傳播 + Adam） ============
m = [[[[0.0] * len(r) for r in W], [0.0] * len(b)] for W, b in layers]  # 一階動量
v = [[[[0.0] * len(r) for r in W], [0.0] * len(b)] for W, b in layers]  # 二階動量
B1, B2, EPS = 0.9, 0.999, 1e-8
xs_n = [nx(x) for x in Xtr]
ys_n = [ny(y) for y in Ytr]
log_rows = []

print('開始訓練：架構', sizes, '激活函數', ACT, '週期', EPOCHS)
for ep in range(1, EPOCHS + 1):
    # 梯度歸零
    gW = [[[0.0] * len(r) for r in W] for W, _ in layers]
    gb = [[0.0] * len(b) for _, b in layers]
    loss = 0.0
    for xn, yn in zip(xs_n, ys_n):
        outs = forward(xn)
        err = outs[-1][0] - yn
        loss += err * err
        delta = [2 * err / len(xs_n)]               # MSE 對輸出的偏微分
        for k in range(len(layers) - 1, -1, -1):
            W, b = layers[k]
            a_in = outs[k]
            for j in range(len(b)):
                gb[k][j] += delta[j]
                for i in range(len(a_in)):
                    gW[k][i][j] += a_in[i] * delta[j]
            if k > 0:                               # 誤差往前一層傳
                delta = [act_grad(a_in[i]) * sum(W[i][j] * delta[j] for j in range(len(b)))
                         for i in range(len(a_in))]
    loss /= len(xs_n)
    # Adam 更新權重
    for k, (W, b) in enumerate(layers):
        for i in range(len(W)):
            for j in range(len(b)):
                g = gW[k][i][j]
                m[k][0][i][j] = B1 * m[k][0][i][j] + (1 - B1) * g
                v[k][0][i][j] = B2 * v[k][0][i][j] + (1 - B2) * g * g
                mh = m[k][0][i][j] / (1 - B1 ** ep)
                vh = v[k][0][i][j] / (1 - B2 ** ep)
                W[i][j] -= LR * mh / (math.sqrt(vh) + EPS)
        for j in range(len(b)):
            g = gb[k][j]
            m[k][1][j] = B1 * m[k][1][j] + (1 - B1) * g
            v[k][1][j] = B2 * v[k][1][j] + (1 - B2) * g * g
            mh = m[k][1][j] / (1 - B1 ** ep)
            vh = v[k][1][j] / (1 - B2 ** ep)
            b[j] -= LR * mh / (math.sqrt(vh) + EPS)
    if ep == 1 or ep % 100 == 0:
        rmse_c = math.sqrt(loss) * (Y_MAX - Y_MIN)   # 換算回 °C 較直觀
        log_rows.append((ep, loss, rmse_c))
        if ep == 1 or ep % 500 == 0:
            print('  週期 {:>5}  loss(MSE, 正規化) = {:.6f}  ≈ RMSE {:.2f}°C'.format(ep, loss, rmse_c))

# ============ 6. 對照組：線性迴歸（最小平方法） ============
mx = sum(Xtr) / len(Xtr)
my = sum(Ytr) / len(Ytr)
slope = sum((x - mx) * (y - my) for x, y in zip(Xtr, Ytr)) / sum((x - mx) ** 2 for x in Xtr)
intercept = my - slope * mx


def lin_predict(adc):
    return slope * adc + intercept


# ============ 7. 評估（只用測試集） ============
def metrics(pred_fn, xs, ys):
    errs = [pred_fn(x) - y for x, y in zip(xs, ys)]
    mae = sum(abs(e) for e in errs) / len(errs)
    rmse = math.sqrt(sum(e * e for e in errs) / len(errs))
    return mae, rmse, max(abs(e) for e in errs)


nn_m = metrics(predict, Xte, Yte)
lin_m = metrics(lin_predict, Xte, Yte)
nn_tr = metrics(predict, Xtr, Ytr)

os.makedirs(RESULTS, exist_ok=True)
summary = [
    '資料檔：{}{}'.format(os.path.basename(data_path), '（模擬資料）' if SIMULATED else ''),
    '資料筆數：全部 {}，訓練 {}，測試 {}'.format(len(X), len(Xtr), len(Xte)),
    '神經網路架構：{}，激活 {}，週期 {}，學習率 {}'.format(sizes, ACT, EPOCHS, LR),
    '',
    '測試集評估（單位 °C）      MAE     RMSE    最大誤差',
    '神經網路（訓練集）     {:7.2f}  {:7.2f}  {:7.2f}'.format(*nn_tr),
    '神經網路（測試集）     {:7.2f}  {:7.2f}  {:7.2f}'.format(*nn_m),
    '線性迴歸（測試集）     {:7.2f}  {:7.2f}  {:7.2f}'.format(*lin_m),
    '',
    '線性迴歸公式：溫度 = {:.5f} × ADC + {:.3f}'.format(slope, intercept),
    '',
    '驗證用預測值（上傳到 D1 mini 後應得到幾乎相同的結果）：',
]
for a in (150, 260, 284, 400, 600):
    summary.append('  ADC {:>4} → 神經網路 {:6.2f}°C ／ 線性 {:6.2f}°C'.format(a, predict(a), lin_predict(a)))
text = '\n'.join(summary)
print('\n' + text)
with open(os.path.join(RESULTS, 'metrics.txt'), 'w', encoding='utf-8') as f:
    f.write(text + '\n')

with open(os.path.join(RESULTS, 'training_log.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['epoch', 'loss_mse_normalized', 'rmse_c'])
    for row in log_rows:
        w.writerow([row[0], '{:.6f}'.format(row[1]), '{:.3f}'.format(row[2])])

with open(os.path.join(RESULTS, 'test_predictions.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['adc', 'true_c', 'nn_pred_c', 'nn_err_c', 'linear_pred_c', 'linear_err_c'])
    for x, y in sorted(zip(Xte, Yte)):
        p, q = predict(x), lin_predict(x)
        w.writerow([x, y, round(p, 2), round(p - y, 2), round(q, 2), round(q - y, 2)])

# ============ 8. 匯出權重給 D1 mini ============
with open(MODEL_OUT, 'w', encoding='utf-8') as f:
    f.write('# 由 pc/train_model.py 自動產生，請勿手動修改\n')
    f.write('# 資料：{}，測試集 MAE {:.2f}°C\n'.format(os.path.basename(data_path), nn_m[0]))
    f.write('X_MIN = {!r}\nX_MAX = {!r}\nY_MIN = {!r}\nY_MAX = {!r}\n'.format(X_MIN, X_MAX, Y_MIN, Y_MAX))
    f.write('ACT = {!r}\n'.format(ACT))
    f.write('LAYERS = [\n')
    for W, b in layers:
        Wr = [[round(val, 6) for val in r] for r in W]
        br = [round(val, 6) for val in b]
        f.write('    ({!r},\n     {!r}),\n'.format(Wr, br))
    f.write(']\n')
print('\n已匯出模型 →', MODEL_OUT)
print('下一步：在 Thonny 把 model_params.py 上傳到 D1 mini，再執行 lab_c_ai_monitor.py')

# ============ 9. 畫圖（選用，需要 matplotlib） ============
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for name in ('Microsoft JhengHei', 'PingFang TC', 'Noto Sans CJK TC', 'WenQuanYi Zen Hei'):
        if any(name == fe.name for fe in font_manager.fontManager.ttflist):
            plt.rcParams['font.family'] = name
            break
    plt.rcParams['axes.unicode_minus'] = False

    lo, hi = min(X), max(X)
    grid = [lo + (hi - lo) * i / 200 for i in range(201)]
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    ax.scatter(Xtr, Ytr, s=18, c='#2a6fdb', label='訓練資料')
    ax.scatter(Xte, Yte, s=36, facecolors='none', edgecolors='#e8590c', linewidths=1.5, label='測試資料')
    ax.plot(grid, [predict(g) for g in grid], c='#2b8a3e', lw=2.2, label='神經網路預測')
    ax.plot(grid, [lin_predict(g) for g in grid], c='#868e96', lw=1.5, ls='--', label='線性迴歸（對照）')
    ax.set_xlabel('ADC 值（A0）')
    ax.set_ylabel('溫度 (°C)')
    ax.set_title('ADC → 溫度 迴歸結果' + ('（模擬資料）' if SIMULATED else ''))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, 'fit_plot.png'))

    fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
    ax.plot([r[0] for r in log_rows], [r[2] for r in log_rows], c='#2a6fdb', lw=2)
    ax.set_yscale('log')
    ax.set_xlabel('訓練週期 (epoch)')
    ax.set_ylabel('訓練集 RMSE (°C)')
    ax.set_title('訓練損失下降曲線')
    ax.grid(alpha=0.3, which='both')
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, 'loss_curve.png'))
    print('已輸出圖表 → results/fit_plot.png、results/loss_curve.png')
except ImportError:
    print('（未安裝 matplotlib，略過畫圖。Thonny：工具 / 管理套件 → 搜尋 matplotlib 安裝）')
