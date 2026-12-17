============================================================
  期末專題 D1 mini 部分（30%）執行說明
  題目：AI 敲擊節奏密碼鎖
        —— D1 mini × Thonny(Python) 分類神經網路 LAB
============================================================

一、這個 LAB 在做什麼
------------------------------------------------------------
每個人敲按鈕的節奏都有自己的習慣（按多久、隔多久）。
本 LAB 讓神經網路學會「主人的敲法」：
  - 敲的節奏像主人 → 通過（LED 亮 1 秒，安靜不響）
  - 不像主人       → 蜂鳴器警報 3 秒
就算別人知道密碼是「敲 5 下」、也看過主人示範，
只要敲法不像，就會發出警報（模仿得很像時仍可能被放行，見第七節）。

三個步驟，全部在 Thonny 完成：
  LAB A 蒐集資料（D1 mini）：主人和別人各敲約 30 次，存成 taps.csv
  LAB B 訓練模型（電腦 Python）：分類神經網路 9→8→1，匯出權重
  LAB C AI 密碼鎖（D1 mini）：模型在 D1 mini 上判斷，不需要網路

※ 用 Claude Code 在本機直接操作 D1 mini（不用 Thonny）的完整步驟：HANDOFF.md

二、檔案說明
------------------------------------------------------------
d1mini/                  ← 這個資料夾的檔案都要上傳到 D1 mini
  config.py                設定（腳位、敲幾下、判斷門檻、警報長度）
  hw.py                    按鈕、LED、蜂鳴器，以及記錄節奏的函式
  lab_a_collect.py         LAB A 蒐集資料
  nn_model.py              在 D1 mini 上執行的神經網路（只做預測）
  model_params.py          模型權重（LAB B 自動產生）
  lab_c_lock.py            LAB C 密碼鎖主程式（可另存為 main.py 開機自動執行）
  test_hw.py               接線測試（蜂鳴器響一聲 + 15 秒按鈕偵測）
pc/                      ← 在電腦上執行
  train_model.py           LAB B 訓練、評估、匯出權重、畫圖
  make_sample_data.py      產生「模擬」資料（還沒敲之前測試流程用）
data/
  taps_sample_SIMULATED.csv  模擬資料（非實測！）
  taps.csv                 ← 請放 LAB A 實際敲出來的資料（檔名固定）
results/                 ← train_model.py 自動輸出
  metrics.txt / test_predictions.csv / training_log.csv
  rhythm_compare.png / test_probability.png / loss_curve.png
images/                  系統架構圖、接線圖、流程圖（報告與簡報用）
docs/                    報告章節 docx、簡報 pptx、測試紀錄 xlsx
tools/                   重新產生 docs/ 的程式（實測後執行）

三、材料與接線
------------------------------------------------------------
  D1 mini、按壓開關 ×2、無源蜂鳴器、麵包板、公對公杜邦線、Micro-USB 線
  無源蜂鳴器：+ → D5，- → G
  按鈕 1（敲擊鍵）：一腳 → D6，另一腳 → G
  按鈕 2（功能鍵）：一腳 → D7，另一腳 → G
  LED：使用板上內建 LED（D4），不用接線
  ※ 按鈕使用 D1 mini 內部上拉電阻，不用另外接電阻。
  ※ 兩腳按鈕：兩支腳一定要插在「不同排」（直著插）。
    如果兩支腳插在同一排，等於一直被按著，程式會一直讀到 0。
  接線圖：images/wiring.png（原理圖）
  400 孔麵包板實際插法（建議）：images/breadboard_400.png
    - D1 mini 兩側是排母（孔），放在麵包板外，用公對公杜邦線直接插
    - USB 朝上看：左排 5V、G、D4、D3、D2、D1、RX、TX；
                  右排 3V3、D8、D7、D6、D5、D0、A0、RST
    - G → 左側藍色 - 軌；再用一條黑線把左右兩條 - 軌接通（共地）
    - 蜂鳴器很大（直徑約 12 mm，約 5 孔寬），會蓋住旁邊的孔，
      所以讓它跨過中間溝槽：+ 腳 e13、- 腳 f13；
      D5 → a13，j13 → 右側 - 軌
    - 按鈕 1：c18、c20，D6 → a18，a20 → 左側 - 軌
    - 按鈕 2：c23、c25，D7 → a23，a25 → 左側 - 軌

四、環境設定
------------------------------------------------------------
  1. 安裝 Thonny、CH340 驅動、MicroPython 韌體（課本「課前準備」）
  2. Thonny Shell 輸入 print('hello') 有回應 → D1 mini 連線成功
  3. 電腦端訓練用 Thonny 內建的 Python 3 即可，不用另外裝套件
     （想輸出圖表才需要 matplotlib：Thonny「工具 / 管理套件」搜尋安裝）

五、操作步驟
------------------------------------------------------------
【先確認接線】（直譯器選 MicroPython (ESP8266)）
  在 Shell 輸入以下三行，按住按鈕時應該印出 0、放開時印出 1：
    >>> from machine import Pin
    >>> b = Pin(12, Pin.IN, Pin.PULL_UP)
    >>> b.value()

【LAB A 蒐集資料】
  1. 把 d1mini 資料夾中的 config.py、hw.py、lab_a_collect.py
     各自「另存新檔 → MicroPython 裝置」，檔名不變。
  2. 先決定主人的密碼節奏，例如「噠 噠 噠 —— 噠 長按」（固定 5 下）。
  3. 開啟 lab_a_collect.py 按 F5，Shell 問誰在敲時輸入 1（主人），
     主人用敲擊鍵敲約 30 次，每次敲完會自動存一筆；按功能鍵結束。
  4. 再按 F5，輸入 0（別人），請 2~3 位同學看主人示範後模仿著敲，
     共約 30 次。主人也可以故意敲錯幾次，一樣記成 0。
     ※ 「別人」的資料越像主人，訓練出來的鎖越難被騙。
  5. Thonny「檢視 / 檔案」→ 裝置上的 taps.csv 按右鍵「下載到…」，
     存成電腦的 d1mini_rhythm_lock/data/taps.csv。

【LAB B 訓練模型】（直譯器改成「本機 Python 3」）
  1. 工具 / 選項 / 直譯器 → 選「本機 Python 3」。
  2. 開啟 pc/train_model.py 按 F5（約 5~30 秒）。
     有 data/taps.csv 就用實測資料；沒有就用模擬資料並出現警告。
  3. 看 Shell 的測試結果：
       準確率 Accuracy：判斷對的比例
       誤接受率 FAR：別人被放行的比例（越低越安全）
       誤拒絕率 FRR：主人被擋下的比例（越低越方便）
     結果與圖表在 results/，權重自動寫入 d1mini/model_params.py。
  4. FAR 太高：多蒐集「模仿主人」的資料，或把門檻 THRESHOLD 調高
     （train_model.py 和 config.py 兩邊要一致）。
     FRR 太高：主人多敲幾次，盡量每次都用同樣的敲法。

【LAB C AI 密碼鎖】（直譯器改回 MicroPython (ESP8266)）
  1. 把 nn_model.py、model_params.py、lab_c_lock.py 另存到 MicroPython 裝置
     （每次重新訓練後，都要重新上傳 model_params.py）。
  2. 開啟 lab_c_lock.py 按 F5，LED 閃 2 下表示準備好。
  3. 用敲擊鍵敲 5 下：
        像主人 → LED 亮 1 秒，安靜不響
        不像主人 → 蜂鳴器警報 3 秒
        只敲幾下就停（2 秒內沒再按）→ 直接警報
     Shell 會印出：LOG,第幾次,主人機率,結果(PASS/ALARM/SHORT),推論時間us
     可以直接複製到 docs/測試紀錄.xlsx。
  4. 脫離電腦展示：把 lab_c_lock.py 另存到裝置並命名為 main.py，
     接行動電源即可自動執行。（要改回來時，在 Thonny 按 STOP 後刪除 main.py）

六、常見問題
------------------------------------------------------------
  - ImportError: no module named 'model_params' → 尚未上傳 model_params.py
  - 按鈕沒反應或一直是 0 → 用「先確認接線」的方法檢查；兩支腳是否插在不同排
  - 蜂鳴器不響 → 確認是 D5、+ 腳方向；無源蜂鳴器一定要用程式送 PWM 才會響
  - 主人常被擋下 → 多蒐集主人資料後重新訓練，並盡量用一致的敲法
  - 一按就算好幾下 → 把 config.py 的 DEBOUNCE_MS 調大（例如 40）

七、注意事項
------------------------------------------------------------
  - results/ 目前是 2026/12/16 的實測結果（主人 30 筆、別人 45 筆）。
    lab_c_owner.txt、lab_c_others.txt 是實機測試的 LOG：
    主人被擋 2/20 = 10.0%，看過示範的模仿者被放行 17/20 = 85.0%。
  - data/taps_sample_SIMULATED.csv 是模擬資料，只用來確認程式能跑。
  - data/taps_old_even_rhythm.csv 是第一次錄的舊節奏（21 筆），沒有用來訓練。
  - 本作品為課程原型，只用來示範 AI 分類，不是真正的安全門鎖。
