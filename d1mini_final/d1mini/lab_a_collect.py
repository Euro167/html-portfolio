# =============================================================
#  LAB A：蒐集訓練資料（在 D1 mini 上執行）
#  -------------------------------------------------------------
#  做法：把熱敏電阻探頭和「參考溫度計」一起放進同一杯水，
#        等兩者穩定後，在 Thonny Shell 輸入參考溫度計的讀值，
#        程式會立刻量 ADC 平均值，並把「ADC,溫度」存進 data.csv。
#  建議：熱水慢慢降溫到室溫、再加冰塊，每 1~2°C 記一筆，
#        至少 30 筆，範圍涵蓋要量的溫度（本專題約 5~60°C）。
#  完成後：Thonny「檢視 / 檔案」→ 在 MicroPython 裝置的 data.csv
#          按右鍵 →「下載到 …」存到電腦的 data 資料夾。
# =============================================================
import sensor

FILE = 'data.csv'


def count_rows():
    """計算目前 data.csv 已有幾筆資料（第一行是標題）"""
    try:
        with open(FILE) as f:
            return max(0, len(f.readlines()) - 1)
    except OSError:                       # 檔案不存在
        with open(FILE, 'w') as f:
            f.write('adc,temp_c\n')       # 建立標題列
        return 0


print('=== LAB A 資料蒐集 ===')
print('目前已有', count_rows(), '筆資料')
print('指令：輸入溫度數字並按 Enter = 記錄一筆')
print('      p = 只看目前 ADC 值   u = 刪除上一筆   q = 結束')

while True:
    cmd = input('\n參考溫度(°C) > ').strip()

    if cmd == 'q':                        # 結束
        break

    if cmd == 'p':                        # 預覽目前 ADC
        print('目前 ADC 平均值 =', round(sensor.read_avg(50), 1))
        continue

    if cmd == 'u':                        # 刪除最後一筆（輸入錯誤時用）
        with open(FILE) as f:
            lines = f.readlines()
        if len(lines) > 1:
            removed = lines.pop()
            with open(FILE, 'w') as f:
                for line in lines:
                    f.write(line)
            print('已刪除：', removed.strip())
        continue

    try:
        temp = float(cmd)
    except ValueError:
        print('請輸入數字，例如 25.5')
        continue

    adc = sensor.read_avg(50)            # 取 50 筆平均，資料更穩定
    with open(FILE, 'a') as f:
        f.write('{:.1f},{:.1f}\n'.format(adc, temp))
    print('已記錄：ADC = {:.1f}，溫度 = {:.1f}°C（共 {} 筆）'.format(
        adc, temp, count_rows()))

print('結束，共', count_rows(), '筆。請把 data.csv 下載到電腦。')
