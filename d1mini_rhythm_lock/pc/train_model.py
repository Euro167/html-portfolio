# =============================================================
#  LAB B：在電腦上訓練「敲擊節奏 → 是不是主人」分類神經網路
#  -------------------------------------------------------------
#  執行：Thonny「工具 / 選項 / 直譯器」選「本機 Python 3」→ F5
#        不用安裝任何套件（有 matplotlib 才會多輸出圖表）
#  輸入：../data/taps.csv（LAB A 敲出來的資料）
#        找不到時改用模擬資料 taps_sample_SIMULATED.csv
#  輸出：../d1mini/model_params.py  ← 上傳到 D1 mini
#        ../results/metrics.txt、test_predictions.csv、training_log.csv、*.png
#
#  模型：9 個時間 → Dense(8, tanh) → Dense(1, sigmoid) → 主人機率
#  損失函數：二元交叉熵 (Binary Cross-Entropy)；最佳化：Adam
# =============================================================
import csv
import math
import os
import random
import sys

# ---------- 超參數 ----------
HIDDEN = 8             # 隱藏層神經元數量
EPOCHS = 2000          # 訓練週期
LR = 0.01              # 學習率
TEST_RATIO = 0.25      # 每一類各保留 25% 當測試集
RANDOM_NEG = 100       # 額外自動產生的「亂敲」負樣本（只加進訓練集）
THRESHOLD = 0.5        # 判斷門檻（要和 D1 mini 的 config.py 一致）
SEED = 1

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(BASE, '..'))
DATA_REAL = os.path.join(ROOT, 'data', 'taps.csv')
DATA_SIM = os.path.join(ROOT, 'data', 'taps_sample_SIMULATED.csv')
RESULTS = os.path.join(ROOT, 'results')
MODEL_OUT = os.path.join(ROOT, 'd1mini', 'model_params.py')

# ============ 1. 讀取資料 ============
if len(sys.argv) > 1:
    data_path = sys.argv[1]
elif os.path.exists(DATA_REAL):
    data_path = DATA_REAL
else:
    data_path = DATA_SIM
SIMULATED = 'SIMULATED' in os.path.basename(data_path)

X, Y = [], []
with open(data_path, encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    for row in reader:
        if row:
            Y.append(int(row[0]))
            X.append([float(v) for v in row[1:]])
N_FEAT = len(X[0])
print('讀取資料：', data_path)
print('主人 {} 筆，別人 {} 筆，每筆 {} 個特徵'.format(Y.count(1), Y.count(0), N_FEAT))
if SIMULATED:
    print('⚠ 目前用的是「模擬資料」，正式成果請改用 LAB A 實測的 data/taps.csv')

# ============ 2. 分割訓練 / 測試集（每一類各取 25% 當測試） ============
random.seed(SEED)
train_idx, test_idx = [], []
for lab in (0, 1):
    idx = [i for i in range(len(Y)) if Y[i] == lab]
    random.shuffle(idx)
    k = max(1, int(len(idx) * TEST_RATIO))
    test_idx += idx[:k]
    train_idx += idx[k:]
Xtr = [X[i] for i in train_idx]
Ytr = [Y[i] for i in train_idx]
Xte = [X[i] for i in test_idx]
Yte = [Y[i] for i in test_idx]

# 自動產生「亂敲」的負樣本：讓模型知道「完全不像的節奏」也要拒絕。
# 範圍取實際資料的最小~最大值，只加進訓練集，不影響測試結果的公平性。
lo = min(min(r) for r in X)
hi = max(max(r) for r in X)
for _ in range(RANDOM_NEG):
    Xtr.append([random.uniform(lo, hi) for _ in range(N_FEAT)])
    Ytr.append(0)

# ============ 3. 正規化（每個特徵各自縮放到 0~1） ============
X_MIN = [min(r[i] for r in Xtr) for i in range(N_FEAT)]
X_MAX = [max(r[i] for r in Xtr) for i in range(N_FEAT)]


def norm(row):
    return [(row[i] - X_MIN[i]) / (X_MAX[i] - X_MIN[i]) for i in range(N_FEAT)]


# ============ 4. 建立神經網路 9 → 8 → 1 ============
def init(n_in, n_out):
    lim = math.sqrt(6 / (n_in + n_out))          # Xavier 初始化
    return [[random.uniform(-lim, lim) for _ in range(n_out)] for _ in range(n_in)], [0.0] * n_out


W1, b1 = init(N_FEAT, HIDDEN)
W2, b2 = init(HIDDEN, 1)


def sigmoid(s):
    if s < -30:
        return 0.0
    return 1 / (1 + math.exp(-s))


def forward(xn):
    h = [math.tanh(b1[j] + sum(xn[i] * W1[i][j] for i in range(N_FEAT))) for j in range(HIDDEN)]
    p = sigmoid(b2[0] + sum(h[j] * W2[j][0] for j in range(HIDDEN)))
    return h, p


def predict(row):
    return forward(norm(row))[1]


# ============ 5. 訓練（反向傳播 + Adam） ============
params = [W1, b1, W2, b2]


def zeros_like(p):
    return [[0.0] * len(r) for r in p] if isinstance(p[0], list) else [0.0] * len(p)


m = [zeros_like(p) for p in params]
v = [zeros_like(p) for p in params]
B1, B2, EPS = 0.9, 0.999, 1e-8
Xn = [norm(r) for r in Xtr]
log_rows = []


def adam_step(k, p, g, ep):
    """對第 k 組參數做一次 Adam 更新（p、g 可為一維或二維 list）"""
    rows = range(len(p)) if isinstance(p[0], list) else [None]
    for i in rows:
        pr = p[i] if i is not None else p
        gr = g[i] if i is not None else g
        mr = m[k][i] if i is not None else m[k]
        vr = v[k][i] if i is not None else v[k]
        for j in range(len(pr)):
            mr[j] = B1 * mr[j] + (1 - B1) * gr[j]
            vr[j] = B2 * vr[j] + (1 - B2) * gr[j] * gr[j]
            mh = mr[j] / (1 - B1 ** ep)
            vh = vr[j] / (1 - B2 ** ep)
            pr[j] -= LR * mh / (math.sqrt(vh) + EPS)


print('開始訓練：9 → {} → 1，週期 {}'.format(HIDDEN, EPOCHS))
n = len(Xn)
for ep in range(1, EPOCHS + 1):
    gW1 = [[0.0] * HIDDEN for _ in range(N_FEAT)]
    gb1 = [0.0] * HIDDEN
    gW2 = [[0.0] for _ in range(HIDDEN)]
    gb2 = [0.0]
    loss, correct = 0.0, 0
    for xn, y in zip(Xn, Ytr):
        h, p = forward(xn)
        pc = min(max(p, 1e-7), 1 - 1e-7)
        loss -= y * math.log(pc) + (1 - y) * math.log(1 - pc)   # 二元交叉熵
        correct += (p >= THRESHOLD) == (y == 1)
        d_out = (p - y) / n                    # sigmoid + 交叉熵 的梯度剛好是 p - y
        gb2[0] += d_out
        for j in range(HIDDEN):
            gW2[j][0] += h[j] * d_out
            d_h = (1 - h[j] * h[j]) * W2[j][0] * d_out           # tanh 的導數 1 - h²
            gb1[j] += d_h
            for i in range(N_FEAT):
                gW1[i][j] += xn[i] * d_h
    for k, (p_, g_) in enumerate(zip(params, [gW1, gb1, gW2, gb2])):
        adam_step(k, p_, g_, ep)
    loss /= n
    if ep == 1 or ep % 50 == 0:
        log_rows.append((ep, loss, correct / n))
    if ep == 1 or ep % 400 == 0:
        print('  週期 {:>5}  loss = {:.4f}  訓練準確率 = {:.1%}'.format(ep, loss, correct / n))


# ============ 6. 評估（只用測試集的真實資料） ============
def evaluate(xs, ys, th):
    tp = fn = tn = fp = 0
    for row, y in zip(xs, ys):
        ok = predict(row) >= th
        if y == 1:
            tp += ok
            fn += not ok
        else:
            fp += ok
            tn += not ok
    acc = (tp + tn) / len(ys)
    far = fp / (fp + tn) if fp + tn else 0     # 誤接受率：別人被當成主人
    frr = fn / (tp + fn) if tp + fn else 0     # 誤拒絕率：主人被擋下
    return acc, far, frr, tp, fn, tn, fp


acc, far, frr, tp, fn, tn, fp = evaluate(Xte, Yte, THRESHOLD)
os.makedirs(RESULTS, exist_ok=True)
lines = [
    '資料檔：{}{}'.format(os.path.basename(data_path), '（模擬資料）' if SIMULATED else ''),
    '真實資料：主人 {} 筆、別人 {} 筆；訓練集另加亂敲負樣本 {} 筆'.format(Y.count(1), Y.count(0), RANDOM_NEG),
    '測試集：主人 {} 筆、別人 {} 筆（訓練時沒看過）'.format(Yte.count(1), Yte.count(0)),
    '神經網路：{} → {} (tanh) → 1 (sigmoid)，週期 {}，學習率 {}'.format(N_FEAT, HIDDEN, EPOCHS, LR),
    '',
    '門檻 {} 的測試結果'.format(THRESHOLD),
    '  準確率 Accuracy      = ({} + {}) / {} = {:.1%}'.format(tp, tn, len(Yte), acc),
    '  誤接受率 FAR（別人被放行）= {} / ({} + {}) = {:.1%}'.format(fp, fp, tn, far),
    '  誤拒絕率 FRR（主人被擋下）= {} / ({} + {}) = {:.1%}'.format(fn, tp, fn, frr),
    '',
    '混淆矩陣              判斷=主人  判斷=別人',
    '  實際=主人            {:>5}      {:>5}'.format(tp, fn),
    '  實際=別人            {:>5}      {:>5}'.format(fp, tn),
    '',
    '不同門檻的比較（門檻越高越安全，但主人越容易被擋）',
    '  門檻    準確率    FAR      FRR',
]
for th in (0.3, 0.5, 0.7, 0.9):
    a, fa, fr = evaluate(Xte, Yte, th)[:3]
    lines.append('  {:.1f}    {:6.1%}   {:6.1%}   {:6.1%}'.format(th, a, fa, fr))
owner_mean = [sum(X[i][j] for i in range(len(X)) if Y[i] == 1) / Y.count(1) for j in range(N_FEAT)]
lines += ['', '驗證用（上傳到 D1 mini 後在 Shell 執行可比對）：',
          '  主人平均節奏 {} → 機率 {:.4f}'.format([round(t, 3) for t in owner_mean], predict(owner_mean))]
text = '\n'.join(lines)
print('\n' + text)
with open(os.path.join(RESULTS, 'metrics.txt'), 'w', encoding='utf-8') as f:
    f.write(text + '\n')

with open(os.path.join(RESULTS, 'training_log.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['epoch', 'loss_bce', 'train_accuracy'])
    for r in log_rows:
        w.writerow([r[0], '{:.5f}'.format(r[1]), '{:.4f}'.format(r[2])])

with open(os.path.join(RESULTS, 'test_predictions.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['true_label'] + header[1:] + ['owner_prob', 'predicted', 'correct'])
    for row, y in zip(Xte, Yte):
        p = predict(row)
        w.writerow([y] + row + [round(p, 4), int(p >= THRESHOLD), int((p >= THRESHOLD) == (y == 1))])

# ============ 7. 匯出權重給 D1 mini ============
with open(MODEL_OUT, 'w', encoding='utf-8') as f:
    f.write('# 由 pc/train_model.py 自動產生，請勿手動修改\n')
    f.write('# 資料：{}，測試準確率 {:.1%}\n'.format(os.path.basename(data_path), acc))
    f.write('X_MIN = {!r}\n'.format([round(x, 6) for x in X_MIN]))
    f.write('X_MAX = {!r}\n'.format([round(x, 6) for x in X_MAX]))
    f.write('LAYERS = [\n')
    for W, b in ((W1, b1), (W2, b2)):
        f.write('    ({!r},\n     {!r}),\n'.format([[round(x, 6) for x in r] for r in W], [round(x, 6) for x in b]))
    f.write(']\n')
print('\n已匯出模型 →', MODEL_OUT)
print('下一步：在 Thonny 把 model_params.py 上傳到 D1 mini，再執行 lab_c_lock.py')

# ============ 8. 畫圖（選用，需要 matplotlib） ============
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    names = {fe.name for fe in font_manager.fontManager.ttflist}
    for fn_ in ('Microsoft JhengHei', 'PingFang TC', 'Noto Sans CJK TC', 'WenQuanYi Zen Hei'):
        if fn_ in names:
            plt.rcParams['font.family'] = fn_
            break
    plt.rcParams['axes.unicode_minus'] = False
    tag = '（模擬資料）' if SIMULATED else ''

    # (a) 節奏比較：主人 vs 別人 的平均時間
    other_mean = [sum(X[i][j] for i in range(len(X)) if Y[i] == 0) / Y.count(0) for j in range(N_FEAT)]
    labels = ['按{}'.format(j // 2 + 1) if j % 2 == 0 else '間{}'.format(j // 2 + 1) for j in range(N_FEAT)]
    fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=150)
    xs = range(N_FEAT)
    ax.bar([x - 0.2 for x in xs], owner_mean, 0.4, color='#2a6fdb', label='主人')
    ax.bar([x + 0.2 for x in xs], other_mean, 0.4, color='#e8590c', label='別人（模仿）')
    ax.set_xticks(list(xs))
    ax.set_xticklabels(labels)
    ax.set_ylabel('平均時間（秒）')
    ax.set_title('主人與別人的敲擊節奏比較' + tag)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, 'rhythm_compare.png'))

    # (b) 測試集每筆的主人機率
    fig, ax = plt.subplots(figsize=(7.5, 3.4), dpi=150)
    for lab, c, name in ((1, '#2a6fdb', '實際是主人'), (0, '#e8590c', '實際是別人')):
        ps = [predict(r) for r, y in zip(Xte, Yte) if y == lab]
        ax.scatter(ps, [lab + random.uniform(-0.12, 0.12) for _ in ps], s=45, c=c, label=name)
    ax.axvline(THRESHOLD, color='k', ls='--', lw=1.2)
    ax.text(THRESHOLD + 0.01, 0.5, '門檻 {}'.format(THRESHOLD), va='center')
    ax.set_yticks([0, 1])
    ax.set_yticklabels(['別人', '主人'])
    ax.set_xlim(-0.05, 1.05)
    ax.set_xlabel('神經網路輸出：主人機率')
    ax.set_title('測試集判斷結果' + tag)
    ax.legend(loc='center left')
    ax.grid(axis='x', alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, 'test_probability.png'))

    # (c) 損失曲線
    fig, ax = plt.subplots(figsize=(7.5, 3.2), dpi=150)
    ax.plot([r[0] for r in log_rows], [r[1] for r in log_rows], c='#2a6fdb', lw=2)
    ax.set_xlabel('訓練週期 (epoch)')
    ax.set_ylabel('損失 (交叉熵)')
    ax.set_title('訓練損失下降曲線' + tag)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, 'loss_curve.png'))
    print('已輸出圖表 → results/rhythm_compare.png、test_probability.png、loss_curve.png')
except ImportError:
    print('（未安裝 matplotlib，略過畫圖。Thonny：工具 / 管理套件 → 搜尋 matplotlib）')
