# 讀取 LAB C 實機測試紀錄（results/lab_c_owner.txt、lab_c_others.txt）
# 給 make_report_docx.py、make_slides_pptx.py、fill_test_record.py 共用
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')


def read_log(name):
    """回傳 [(機率或 None, 結果, 推論微秒或 None), ...]；檔案不存在回傳 []"""
    path = os.path.join(R, name)
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            p = line.strip().split(',')
            if len(p) == 5 and p[0] == 'LOG' and p[1].isdigit():
                rows.append((None if p[2] == '-' else float(p[2]), p[3],
                             None if p[4] == '-' else int(p[4])))
    return rows


def pct(a, b):
    return '{:.1f}%'.format(100 * a / b)


OWNER = read_log('lab_c_owner.txt')
OTHERS = read_log('lab_c_others.txt')
HAS_LAB_C = bool(OWNER and OTHERS)

if HAS_LAB_C:
    N1, N0 = len(OWNER), len(OTHERS)
    OWNER_PASS = sum(r[1] == 'PASS' for r in OWNER)
    OTHERS_PASS = sum(r[1] == 'PASS' for r in OTHERS)
    OWNER_BLOCK, OTHERS_BLOCK = N1 - OWNER_PASS, N0 - OTHERS_PASS
    FRR, FAR = pct(OWNER_BLOCK, N1), pct(OTHERS_PASS, N0)
    ACC = pct(OWNER_PASS + OTHERS_BLOCK, N1 + N0)
    US = [r[2] for r in OWNER + OTHERS if r[2] is not None]
    MEAN_US = sum(US) / len(US)


def at_threshold(th):
    """用記錄到的機率，計算換成別的門檻時的 (主人被擋數, 別人被放行數)"""
    fr = sum(r[0] is None or r[0] < th for r in OWNER)
    fa = sum(r[0] is not None and r[0] >= th for r in OTHERS)
    return fr, fa
