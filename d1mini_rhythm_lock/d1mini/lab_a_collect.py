# =============================================================
#  LAB A：蒐集節奏資料（在 D1 mini 上執行）
#  -------------------------------------------------------------
#  1. 按 F5 後，在 Shell 輸入這一輪是誰在敲：1 = 主人，0 = 別人
#  2. 用「敲擊鍵」敲 5 下，每敲完一次自動存一筆到 taps.csv
#  3. 按「功能鍵」結束這一輪
#  建議：主人敲 30 次；再找 2~3 位同學，看過主人示範後模仿著敲，
#        共約 30 次（label 0）。主人也可以故意敲錯幾次當作 label 0。
#  完成後：Thonny「檢視 / 檔案」→ 裝置上的 taps.csv 按右鍵
#          「下載到…」，存成電腦的 d1mini_rhythm_lock/data/taps.csv
# =============================================================
import hw
import config as C

FILE = 'taps.csv'
N_FEAT = 2 * C.N_TAPS - 1                    # 5 下 → 9 個特徵


def count():
    """回傳 (主人筆數, 別人筆數)；檔案不存在就建立標題列"""
    try:
        with open(FILE) as f:
            lines = f.readlines()[1:]
    except OSError:
        with open(FILE, 'w') as f:
            names = ['press1']
            for i in range(2, C.N_TAPS + 1):
                names += ['gap' + str(i - 1), 'press' + str(i)]
            f.write('label,' + ','.join(names) + '\n')
        return 0, 0
    own = sum(1 for l in lines if l.startswith('1,'))
    return own, len(lines) - own


own, other = count()
print('=== LAB A 蒐集節奏資料 ===')
print('目前資料：主人 {} 筆，別人 {} 筆'.format(own, other))
try:
    label = str(LABEL)          # 用指令執行時可先設定 LABEL（見 HANDOFF.md）
except NameError:
    label = input('這一輪是誰在敲？ 1 = 主人，0 = 別人 > ').strip()
if label not in ('0', '1'):
    raise SystemExit('請輸入 0 或 1，重新執行')
print('開始！用敲擊鍵敲 {} 下；按功能鍵結束。'.format(C.N_TAPS))

saved = 0
while True:
    r = hw.record_rhythm()
    if r == 'MODE':                          # 按功能鍵 → 結束
        break
    if isinstance(r, tuple):                 # 下數不足，不存
        print('只敲了 {} 下，這次不存，請重敲'.format(r[1]))
        hw.tone(400, 300)
        continue
    with open(FILE, 'a') as f:
        f.write(label + ',' + ','.join('{:.3f}'.format(x) for x in r) + '\n')
    saved += 1
    print('第 {} 筆已存：{}'.format(saved, ' '.join('{:.2f}'.format(x) for x in r)))
    hw.blink(1, 80)

own, other = count()
print('本輪存了 {} 筆。全部：主人 {} 筆，別人 {} 筆'.format(saved, own, other))
print('記得把 taps.csv 下載到電腦的 data 資料夾')
