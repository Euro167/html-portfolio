============================================================
  期末專題 D1 mini 部分（30%）執行說明
  題目：邊緣 AI 嬰兒洗澡水溫監測器
        —— D1 mini × Thonny(Python) 迴歸神經網路 LAB
============================================================

一、這個 LAB 在做什麼
------------------------------------------------------------
熱敏電阻 (NTC) 的「ADC 值 ↔ 溫度」是曲線關係，用一條直線換算
誤差很大（模擬資料測試：直線平均誤差約 2.2°C，最大約 5.9°C；
神經網路約 0.3°C）。在 37~40°C 這種窄範圍的應用（嬰兒洗澡水）
差 2°C 就可能從「適溫」被誤判成「太燙/太冷」。

本 LAB 分三步，全部用 Thonny 完成：
  LAB A 蒐集資料（D1 mini）：量 ADC 值 + 參考溫度計讀值 → data.csv
  LAB B 訓練模型（電腦 Python）：迴歸神經網路 1→8→8→1，匯出權重
  LAB C 邊緣 AI（D1 mini）：模型直接在 D1 mini 上預測溫度，
        用 LED（恆亮/慢閃/快閃）與伺服馬達指針顯示，不需要網路；
        也可選擇用 MQTT 上傳 Adafruit IO 讓手機查看。

與課本 LAB12~14 的差異：課本把 ADC 傳到網頁、在瀏覽器的 ml5
預測（必須連網）；本專題把訓練好的神經網路「搬進 D1 mini」，
斷網也能運作，並加上 LED 與伺服指針的實際應用。

二、檔案說明
------------------------------------------------------------
d1mini/                    ← 這個資料夾的檔案要上傳到 D1 mini
  config.py                  所有設定（腳位、適溫範圍、Wi-Fi/AIO）
  sensor.py                  讀取 A0、取平均
  lab_a_collect.py           LAB A 蒐集資料
  nn_model.py                在 D1 mini 上執行的神經網路（只做預測）
  model_params.py            模型權重（由 LAB B 自動產生）
  lab_c_ai_monitor.py        LAB C 主程式（可另存為 main.py 開機自動執行）
pc/                        ← 在電腦上執行
  train_model.py             LAB B 訓練、評估、匯出權重、畫圖
  make_sample_data.py        產生「模擬」資料（沒接硬體時測試用）
data/
  temperature_sample_SIMULATED.csv   模擬資料（非實測！）
  data.csv                   ← 請放 LAB A 實際量到的資料（檔名固定）
results/                   ← train_model.py 自動輸出
  metrics.txt / test_predictions.csv / training_log.csv
  fit_plot.png / loss_curve.png
images/                    系統架構圖、接線圖、流程圖（報告/簡報用）
docs/                      報告章節 docx、簡報 pptx、測試紀錄 xlsx

三、材料與接線（同課本 LAB12 + LAB22）
------------------------------------------------------------
  D1 mini、NTC 熱敏電阻、16kΩ 電阻、伺服馬達、麵包板、杜邦線、
  參考溫度計（水銀或電子溫度計）、熱水/冰塊、USB 線
  熱敏電阻：3V3 → 16kΩ → A0 ← 熱敏電阻 → G
  伺服馬達：紅線 5V、棕線 G、橘線 D7（GPIO13）
  LED：使用板上內建 LED（D4），不用接線
  接線圖：images/wiring.png
  ※ 探頭放進水裡前，請確認只有金屬探頭碰水，接腳與麵包板保持乾燥。

四、環境設定
------------------------------------------------------------
  1. 安裝 Thonny、CH340 驅動、MicroPython 韌體（課本「課前準備」）
  2. Thonny Shell 輸入 print('hello') 有回應 → D1 mini 連線成功
  3. 電腦端訓練用 Thonny 內建的 Python 3 即可，不用裝任何套件
     （想要輸出圖表才需要 matplotlib：Thonny「工具 / 管理套件」搜尋安裝）

五、操作步驟
------------------------------------------------------------
【LAB A 蒐集資料】（直譯器選 MicroPython (ESP8266)）
  1. 開啟 d1mini 資料夾中的 config.py、sensor.py、lab_a_collect.py，
     各自「另存新檔 → MicroPython 裝置」，檔名不變。
  2. 開啟 lab_a_collect.py 按 F5。
  3. 熱敏電阻探頭與參考溫度計放進同一杯熱水，等讀數穩定後，
     在 Shell 輸入參考溫度（例如 45.5）按 Enter → 記錄一筆。
     其他指令：p = 看目前 ADC、u = 刪除上一筆、q = 結束。
  4. 讓水慢慢降溫，每 1~2°C 記一筆；到室溫後加冰塊繼續。
     建議至少 30 筆，範圍 5~60°C，37~40°C 附近可以記密一點。
  5. Thonny「檢視 / 檔案」→ 在裝置上的 data.csv 按右鍵「下載到…」，
     存成電腦的 d1mini_final/data/data.csv。

【LAB B 訓練模型】（直譯器改成「本機 Python 3」）
  1. 工具 / 選項 / 直譯器 → 選「本機 Python 3」。
  2. 開啟 pc/train_model.py 按 F5（約 5~30 秒）。
     有 data/data.csv 就用實測資料；沒有就自動用模擬資料並出現警告。
  3. 看 Shell 的「測試集評估」：神經網路 MAE 建議 < 1°C。
     結果與圖表在 results/，權重自動寫入 d1mini/model_params.py。
  4. 若誤差太大：多蒐集資料、檢查是否有輸入錯誤的資料點，
     或調整 train_model.py 上方的 EPOCHS、HIDDEN。

【LAB C 邊緣 AI 監測】（直譯器改回 MicroPython (ESP8266)）
  1. 把 nn_model.py、model_params.py、lab_c_ai_monitor.py
     另存到 MicroPython 裝置（每次重新訓練都要重新上傳 model_params.py）。
  2. 開啟 lab_c_ai_monitor.py 按 F5。Shell 會持續印出：
        LOG,秒數,ADC,預測溫度,狀態(COLD/OK/HOT),中文狀態
  3. 比對：把探頭和參考溫度計放進同一杯水，比較預測值與參考值，
     填進 docs/測試紀錄.xlsx 的「準確度比對」工作表。
  4. 狀態顯示：
        適溫 37~40°C：LED 恆亮
        太冷 < 37°C ：LED 慢閃（1 秒）
        太燙 > 40°C ：LED 快閃（0.15 秒）
        伺服指針：20°C 在 180 度、50°C 在 0 度（config.py 可改）
  5. 脫離電腦展示：把 lab_c_ai_monitor.py 另存到裝置並命名為 main.py，
     接行動電源即可自動執行。（要改回來時，在 Thonny 按 STOP 後刪除 main.py）

【選用：上傳雲端】
  1. Adafruit IO 建立 Feed（名稱 thermal，或改 config.py 的 AIO_FEED）。
  2. config.py 填 WIFI_SSID / WIFI_PASS / AIO_USER / AIO_KEY，
     並把 USE_MQTT 改成 True，重新上傳 config.py。
  3. Wi-Fi 15 秒內連不上會自動改成離線模式，LED/伺服仍照常運作。
  ※ AIO 金鑰等同密碼，繳交作業前請把 config.py 的金鑰改回 'AIO_KEY'。

六、常見問題
------------------------------------------------------------
  - ImportError: no module named 'model_params' → 尚未上傳 model_params.py
  - 預測溫度明顯偏差 → 模型是用模擬資料訓練的，請完成 LAB A 後重新訓練
  - 伺服馬達抖動或角度不準 → 伺服用 5V 供電；不同伺服的脈寬範圍略有差異，
    可調整 lab_c_ai_monitor.py 中 servo_angle() 的 26 與 128 兩個數字
  - ADC 一直是 1024 或 0 → 檢查分壓電路接線（是否接到 A0、G）

七、注意事項
------------------------------------------------------------
  - data/temperature_sample_SIMULATED.csv 與 results/ 目前的數字都是
    用「模擬資料」算的（依 NTC 10kΩ、B=3950 的常見規格公式產生），
    只用來確認程式能跑。報告中的測試結果請換成你們自己的實測數據。
  - 本裝置為課程作品，不是醫療或安全認證產品；實際替嬰兒洗澡時
    仍應以手肘/溫度計確認水溫。
