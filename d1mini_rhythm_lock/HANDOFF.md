# 交接：D1 mini「AI 敲擊節奏密碼鎖」——本地實機執行清單

> 給在使用者電腦上執行的 Claude Code。D1 mini 已經用 USB 接在這台電腦上。
> 程式、文件和模型流程都已經寫好，**在模擬環境中測過，但還沒在實機上跑過**。
> 你的工作：在實機上完成「接線檢查 → 硬體測試 → 蒐集資料 → 訓練 → 實機測試 → 更新文件」。
> 需要按按鈕、敲節奏的步驟由使用者動手；你負責下指令、讀輸出、判斷結果、存檔。
> 跟使用者溝通請用**繁體中文**。

## 0. 背景（一定要先讀）

- 課程期末專題的「D1 mini × Python IDE 機器學習 LAB」部分（佔 30%）。
- 原理：主人用按鈕敲 5 下 → 記錄 5 次按住時間 + 4 次間隔 = 9 個特徵 →
  分類神經網路 9→8(tanh)→1(sigmoid) 判斷是不是主人。
  像主人：LED 亮 1 秒、安靜；不像主人：蜂鳴器警報 3 秒。
- 模型在電腦上訓練（`pc/train_model.py`，純 Python，不用 numpy），權重匯出成 `d1mini/model_params.py`，
  再上傳到 D1 mini 執行推論（`d1mini/nn_model.py`）。
- 目前 `results/`、`docs/`、`d1mini/model_params.py` 都是用**模擬資料**產生的，要換成實測結果。
- 韌體：MicroPython ESP8266（課本指定 v1.14）。**ESP8266 的 PWM 頻率上限是 1000 Hz**。
- 使用者偏好：不確定的事要直接說「不確定」，不要猜；計算要完整寫出步驟。

### 硬體與接線（使用者實際接法，400 孔麵包板，D1 mini 放在板外）
D1 mini 兩側是**排母（孔）**，用公對公杜邦線接。USB 朝上看：
- 左排由上往下：5V、**G**、D4、D3、D2、D1、RX、TX
- 右排由上往下：3V3、D8、**D7**、**D6**、**D5**、D0、A0、RST

| 零件 | D1 mini 腳位 | GPIO | 麵包板 |
|---|---|---|---|
| 無源蜂鳴器 | D5 | 14 | 跨溝槽：+ 腳 e13、- 腳 f13；D5→a13；j13→右側 - 軌 |
| 按鈕 1（敲擊鍵） | D6 | 12 | 兩腳 c18、c20；D6→a18；a20→左側 - 軌 |
| 按鈕 2（功能鍵） | D7 | 13 | 兩腳 c23、c25；D7→a23；a25→左側 - 軌 |
| 共地 | G | — | G→左側 - 軌；左右兩條 - 軌用一條線接通 |
| LED | 板上內建 D4 | 2 | 不用接 |

按鈕使用內部上拉（沒按 = 1，按下 = 0），不需要外接電阻。參考圖：`images/breadboard_400.png`。

## 1. 通電測試前：先請使用者確認接線（安全）

從照片看，有兩處**可能接錯**，請使用者實際確認後再繼續：

1. **左排那條接地線（使用者用紅色線）一定要插在 G（第 2 格），不能插在 5V（第 1 格）。**
   插在 5V 的話，整條 - 軌會變成 5V，按下按鈕時 5V 會直接送進 GPIO，可能損壞 D1 mini。
2. **右排三條線要插在 D7、D6、D5（由上往下第 3、4、5 格）。** 照片看起來可能偏上一格，插到了 D8、D7、D6。
   D8（GPIO15）有板上下拉電阻，也是開機檢查腳位，**不能拿來接按鈕**。
   如果偏了，把三條線一起往下移一格，麵包板那頭不用動。
3. 所有接地線，以及連接左右兩條電源軌的那條線，兩端都要插在**藍色 - 那一列**。

## 2. 環境準備（Windows，PowerShell）

```powershell
git clone https://github.com/euro167/html-portfolio.git
cd html-portfolio
git checkout claude/happy-hopper-fppxir
cd d1mini_rhythm_lock
pip install mpremote python-docx python-pptx openpyxl pillow matplotlib
chcp 65001                     # 讓中文輸出不亂碼
$env:PYTHONIOENCODING="utf-8"
```

- **先請使用者關閉 Thonny**，否則它會佔住 COM 埠，mpremote 會連不上。
- 找埠：`mpremote connect list`（找 CH340 / USB-SERIAL）。只有一塊板時，mpremote 會自動連線，下面的指令都可以省略 `connect COMx`。
  如果自動連線失敗，在 `mpremote` 後面加上 `connect COM3`（換成實際的埠號）。
- 確認 MicroPython：`mpremote exec "print('hello')"` → 應該印出 `hello`。
  如果沒反應，可能還沒燒 MicroPython 韌體，請使用者用 Thonny 的「安裝或更新韌體」處理（課本「課前準備」）。

## 3. 上傳程式到 D1 mini

```powershell
mpremote fs cp d1mini/config.py d1mini/hw.py d1mini/nn_model.py d1mini/model_params.py d1mini/lab_a_collect.py d1mini/lab_c_lock.py d1mini/test_hw.py :
mpremote fs ls
```

## 4. 硬體測試

```powershell
mpremote exec "exec(open('test_hw.py').read())"
```
- 蜂鳴器應該響 0.5 秒。接著的 15 秒內，請使用者依序按按鈕 1、按鈕 2。
- 預期輸出：`(1, 1)` → 按按鈕 1 時 `(0, 1)` → 按按鈕 2 時 `(1, 0)`，最後印出「按鈕 1 OK ／ 按鈕 2 OK」。

| 現象 | 可能原因 |
|---|---|
| 一直是 0 | 按鈕兩腳插在同一排，或接地線接到 + 軌 |
| 一直是 1 | 按鈕沒接到 G，或 D 腳位插錯格（例如 D8） |
| 按按鈕 1 卻是按鈕 2 變 | D6、D7 兩條線對調 |
| 蜂鳴器不響 | 先確認接 D5、兩腳不在同一排、- 腳有接地；再把蜂鳴器轉 180 度試試 |

把結果記到 `docs/測試紀錄.xlsx` 的「功能測試」表（TC01～TC04）。

## 5. LAB A：蒐集資料（使用者敲，你下指令）

1. 先請使用者決定主人的密碼節奏，固定敲 5 下，例如「噠 噠 噠 —— 噠 長按」。
2. 主人資料（label 1），目標約 30 筆：
   ```powershell
   mpremote exec "LABEL='1'; exec(open('lab_a_collect.py').read())"
   ```
   每敲滿 5 下會自動存一筆；**按功能鍵（按鈕 2）結束**。這個指令會一直等到使用者按功能鍵，請用夠長的 timeout。
3. 別人的資料（label 0），目標約 30 筆：請 2～3 位同學看過主人示範後模仿著敲。主人也可以故意敲錯幾次。
   ```powershell
   mpremote exec "LABEL='0'; exec(open('lab_a_collect.py').read())"
   ```
4. 下載到電腦：
   ```powershell
   mpremote fs cp :taps.csv data/taps.csv
   ```
   檢查行數與標籤數量，並把明顯有問題的資料列出來給使用者確認（例如某一拍超過 2 秒）。

## 6. LAB B：訓練（電腦）

```powershell
python pc/train_model.py
```
- 有 `data/taps.csv` 時會自動使用實測資料（確認 Shell 沒有「模擬資料」的警告）。
- 輸出：`results/`（metrics.txt、圖表等）和 `d1mini/model_params.py`。
- 把準確率、FAR（別人被放行）、FRR（主人被擋下）告訴使用者，**計算過程要完整寫出**（metrics.txt 裡就有算式）。
- 測試集只有十多筆，結果的變動會比較大，要跟使用者說明這一點。
- FAR 太高：多蒐集模仿資料，或提高門檻（`pc/train_model.py` 和 `d1mini/config.py` 的 THRESHOLD 要一起改）。
  FRR 太高：請主人敲得更一致，或多蒐集主人資料。

上傳新模型：
```powershell
mpremote fs cp d1mini/model_params.py :
```
驗證板上推論和電腦一致：`results/metrics.txt` 最後一行有「主人平均節奏 [...] → 機率 x」，在板上執行：
```powershell
mpremote exec "import nn_model; print(nn_model.predict([貼上那 9 個數字]))"
```
兩邊應該只差小數點後第 3～4 位。

## 7. LAB C：實機測試

每一輪固定次數（例如 20 次）就自動停止，並把輸出存成檔案：
```powershell
mpremote exec "MAX_TRIALS=20; exec(open('lab_c_lock.py').read())" | Tee-Object -FilePath results/lab_c_owner.txt
mpremote exec "MAX_TRIALS=20; exec(open('lab_c_lock.py').read())" | Tee-Object -FilePath results/lab_c_others.txt
```
- 第一輪：主人正常敲 20 次。第二輪：同學模仿敲 20 次。可以再加一輪亂敲 10 次。
- 每一行 `LOG,第幾次,機率,PASS/ALARM/SHORT,推論微秒` 就是一筆紀錄。
- 用 openpyxl 把 LOG 填進 `docs/測試紀錄.xlsx` 的「實機辨識」表：C 欄填「主人 / 別人」、D 欄機率、E 欄結果、F 欄推論時間。
  統計欄位是公式，會自動計算。
  注意：重跑 `tools/make_test_record_xlsx.py` 會覆蓋整份 xlsx，所以**要先重新產生 xlsx，再填入實測資料**。
- 也把功能測試表 TC09～TC16 的實際結果填好。

## 8. 更新報告、簡報、測試紀錄

```powershell
python tools/make_test_record_xlsx.py   # 先產生，再依第 7 步填入實機紀錄
python tools/make_report_docx.py
python tools/make_slides_pptx.py
```
這三支程式會讀取新的 `results/`。偵測到實測資料時，會自動拿掉「模擬資料」的警告字樣。
產生後請提醒使用者手動完成：
- 報告中的紅字〔　〕處：接線照片、運作照片、分工表（組員學號姓名）
- 簡報第 4 頁的三個照片框
- 把報告章節貼進全組的 Word 報告

## 9. 選用：脫離電腦展示

```powershell
mpremote fs cp d1mini/lab_c_lock.py :main.py
```
之後接行動電源就會自動執行。要恢復時：`mpremote fs rm :main.py`。

## 10. 收尾

- 把 `data/taps.csv`、`results/`、`d1mini/model_params.py`、`docs/` 的變更 commit 到 `claude/happy-hopper-fppxir`，並 push。
- 期末繳交（老師的規定）：整理成一個 ZIP 上傳雲端，再把連結交到 iLearn，**截止日 2026/12/29（一）**。
  內容包含：Word 報告（10～12 頁）、簡報（8～12 頁）、程式、實作照片、測試紀錄、3～5 分鐘的展示影片（MP4）、README。
  ZIP 裡只放 `d1mini_rhythm_lock/`；舊的 `d1mini_final/`（熱敏電阻水溫版）是備案，**不要放進去**。
- 提醒使用者：12/30（三）前每個人都要上傳同儕評分表。
