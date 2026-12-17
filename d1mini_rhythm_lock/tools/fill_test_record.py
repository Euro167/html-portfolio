# 用法：先執行 tools/make_test_record_xlsx.py，再執行 python tools/fill_test_record.py
# 把 2026/12/16 的實機測試結果填入 docs/測試紀錄.xlsx。沒有做或沒有確認的項目一律填「未測」。
import os
from openpyxl import load_workbook
import lab_c_results as L

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', '測試紀錄.xlsx')
wb = load_workbook(PATH)
ws = wb['功能測試']
ws['A2'] = '測試日期：2026/12/16　　測試人員：　　　　　韌體：MicroPython ESP8266 v1.14　　黃底欄位請依實測填寫'

RESULT = {
    'TC01': ('回應 hello；韌體 v1.14（2021-02-02）', '通過', '用 mpremote 連線（COM4），未用 Thonny'),
    'TC02': ('按鈕 1 按下 (0,1)、按鈕 2 按下 (1,0)，放開 (1,1)', '通過', '用 test_hw.py 測試'),
    'TC03': ('有聽到蜂鳴器聲音', '通過', ''),
    'TC04': ('', '未測', '尚未確認按住時 LED 是否亮'),
    'TC05': ('顯示「第 1 筆已存」與 9 個時間；主人共存 30 筆', '通過', ''),
    'TC06': ('只敲 1 下時顯示「只敲了 1 下，這次不存，請重敲」', '未測', '敲 3 下的情況未測，短嗶聲未確認'),
    'TC07': ('顯示本輪 45 筆；主人 30 筆、別人 45 筆後結束', '通過', ''),
    'TC08': ('taps.csv 共 75 筆，每筆 label + 9 欄', '通過', '用 mpremote 下載'),
    'TC09': ('準確率 94.4%、FAR 0.0%、FRR 14.3%（測試集 18 筆）', '通過', '詳見「模型評估」表'),
    'TC10': ('電腦 0.9901、板上 0.9895，相差 0.0006', '通過', ''),
    'TC11': (f'{L.N1} 次中 PASS {L.OWNER_PASS} 次；FRR = {L.OWNER_BLOCK} ÷ {L.N1} = {L.FRR}', '通過', '第 1、2 次被擋下'),
    'TC12': (f'{L.N0} 次中只擋下 {L.OTHERS_BLOCK} 次；FAR = {L.OTHERS_PASS} ÷ {L.N0} = {L.FAR}', '未通過', '看過示範的模仿者大多被放行'),
    'TC13': ('', '未測', ''),
    'TC14': ('', '未測', ''),
    'TC15': (f'平均 {L.MEAN_US:.0f} us（最小 {min(L.US)}、最大 {max(L.US)}）', '通過', f'{len(L.US)} 次實機判斷'),
    'TC16': ('', '未測', ''),
}
for r in range(5, 5 + len(RESULT)):
    for c, v in zip((5, 6, 7), RESULT[ws.cell(row=r, column=1).value]):
        ws.cell(row=r, column=c, value=v or None)

ws2 = wb['實機辨識']
data = [('主人', '主人', x) for x in L.OWNER] + [('同學', '別人', x) for x in L.OTHERS]
for r, (who, truth, (p, res, us)) in enumerate(data, 5):
    for c, v in zip((2, 3, 4, 5, 6), (who, truth, p, res, us)):
        ws2.cell(row=r, column=c, value=v)
wb.save(PATH)
print('已填入', len(data), '筆實機紀錄')
