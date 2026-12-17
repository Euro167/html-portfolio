# 用法：python tools/make_report_docx.py（重跑 pc/train_model.py 後執行，會覆蓋 docs/ 內的檔案）
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
import os
import lab_c_results as L
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+os.sep
SIMULATED='模擬資料' in open(R+'results/metrics.txt',encoding='utf-8').read()
M=open(R+'results/metrics.txt',encoding='utf-8').read()
acc=re.search(r'準確率 Accuracy\s*=.*= ([\d.]+%)',M).group(1)
far=re.search(r'FAR（別人被放行）= (.*)',M).group(1)
frr=re.search(r'FRR（主人被擋下）= (.*)',M).group(1)
farp=far.split('= ')[-1]; frrp=frr.split('= ')[-1]
th_rows=[l.split() for l in M.splitlines() if re.match(r'\s+0\.\d\s+',l)]
d=Document()
for s in d.sections: s.left_margin=s.right_margin=Cm(2.2); s.top_margin=s.bottom_margin=Cm(2)
def font(style,size=None,name='Microsoft JhengHei'):
    st=d.styles[style]; st.font.name=name; st._element.rPr.rFonts.set(qn('w:eastAsia'),name)
    if size: st.font.size=Pt(size)
font('Normal',11)
for h,sz in (('Heading 1',16),('Heading 2',13),('Heading 3',12)): font(h,sz)
def P(t,bold=False,color=None,size=None,align=None):
    p=d.add_paragraph(); r=p.add_run(t); r.bold=bold
    if color: r.font.color.rgb=RGBColor.from_string(color)
    if size: r.font.size=Pt(size)
    if align is not None: p.alignment=align
    p.paragraph_format.space_after=Pt(4); p.paragraph_format.line_spacing=1.25
def BL(items):
    for t in items:
        p=d.add_paragraph(style='List Bullet'); p.add_run(t); p.paragraph_format.space_after=Pt(2)
def IMG(f,w,cap):
    d.add_picture(R+f,width=Cm(w)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
    P(cap,size=9,color='495057',align=WD_ALIGN_PARAGRAPH.CENTER)
def CODE(t):
    p=d.add_paragraph(); r=p.add_run(t); r.font.name='Consolas'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Microsoft JhengHei'); r.font.size=Pt(8.5)
    p.paragraph_format.line_spacing=1.0; p.paragraph_format.left_indent=Cm(0.4)
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),'F1F3F5'); p._p.get_or_add_pPr().append(sh)
def TABLE(rows,widths):
    t=d.add_table(rows=len(rows),cols=len(rows[0])); t.style='Table Grid'; t.autofit=False
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            c=t.cell(i,j); c.width=Cm(widths[j]); r=c.paragraphs[0].add_run(str(v)); r.font.size=Pt(9.5)
            if i==0:
                r.bold=True; sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),'DCE6F2'); c._tc.get_or_add_tcPr().append(sh)
    d.add_paragraph()

P('【D1 mini 部分】請貼入期末報告對應章節；紅字〔　〕處請替換成實測資料與照片',color='C92A2A',size=9)
d.add_heading('D1 mini × Python 機器學習 LAB：AI 敲擊節奏密碼鎖',1)
d.add_heading('一、主題',2)
P('以 D1 mini 的按鈕記錄使用者「敲擊節奏」的時間特徵，用 Python（可在 Thonny 執行）完成「蒐集資料 → 訓練分類神經網路 → 把模型放進 D1 mini 即時判斷」的機器學習流程。敲的節奏像主人就通過；不像主人，蜂鳴器就發出警報。')
d.add_heading('二、動機：要解決什麼問題',2)
P('傳統的按鍵密碼只比對「按了什麼」，密碼一旦被偷看或告訴別人就失去保護。但每個人敲擊的習慣不同：按住多久、間隔多長、哪一拍特別慢，這些細微差異可能可以用來辨識身分。這種「行為特徵」辨識的概念，和以打字節奏辨識使用者的研究方向類似。')
P('本專題想驗證：就算別人知道密碼是「敲 5 下」，也看過主人示範，AI 能不能從敲法分辨出來並發出警報（實測結果見第七節）。')
P('效益：',bold=True)
BL(['多一層保護：不只看「敲了幾下」，還看「怎麼敲」，節奏不像就會警報。',
    '低成本：只用 D1 mini、2 個按鈕和 1 個蜂鳴器，不需要攝影機或指紋模組。',
    '離線運作：模型在 D1 mini 上執行，不需要網路與雲端，也不會上傳個人資料。',
    '容易更換主人：換人只要重新敲約 30 次、重新訓練一次（數秒至數十秒）。'])
d.add_heading('三、運用技術的特徵',2)
TABLE([['技術','在本專題中的角色','特徵'],
 ['按鈕 + 內部上拉電阻','輸入','沒按為 1、按下為 0，不用另外接電阻；20 ms 防彈跳'],
 ['ticks_ms 計時','特徵擷取','5 次按住時間 + 4 次間隔時間 = 9 個特徵；精度 1 ms'],
 ['分類神經網路 9→8→1','判斷是不是主人','隱藏層 tanh；輸出層 sigmoid，輸出 0~1 的主人機率'],
 ['二元交叉熵 + Adam','模型訓練','純 Python 實作，Thonny 內建 Python 即可執行，不需安裝套件'],
 ['資料擴增（亂敲負樣本）','提升安全性','自動產生 100 筆隨機節奏當作「別人」，只加入訓練集'],
 ['FAR / FRR 評估','衡量安全與方便','FAR：別人被放行的比例；FRR：主人被擋下的比例'],
 ['邊緣運算 (Edge AI)','在 D1 mini 上推論','共 89 個參數，不需網路'],
 ['PWM 無源蜂鳴器、內建 LED','輸出','不像主人時高低音交替警報；通過時 LED 亮 1 秒']],[3.8,3.2,9.4])
P('參數數量計算：第 1 層 9 × 8 = 72 個權重 + 8 個偏差 = 80；第 2 層 8 × 1 = 8 個權重 + 1 個偏差 = 9；合計 80 + 9 = 89 個參數。',size=10)
d.add_heading('四、系統架構與接線',2)
IMG('images/system_architecture.png',16.5,'圖 1　系統架構')
IMG('images/wiring.png',14,'圖 2　接線圖')
P('〔在此貼上實際接線照片〕',color='C92A2A')
d.add_heading('五、系統原始程式與流程圖說明',2)
IMG('images/workflow.png',13,'圖 3　三個 LAB 的整體流程')
d.add_heading('5-1　LAB A 蒐集節奏（lab_a_collect.py + hw.py，D1 mini）',3)
P('先在 Shell 輸入這一輪的標籤（1 = 主人、0 = 別人），之後每敲滿 5 下就把 9 個時間寫入 taps.csv。按功能鍵結束。主人敲約 30 次；別人的資料請同學看過示範後模仿敲，讓模型學會分辨「很像但不是」的節奏。')
CODE("""t_up = _wait(tap, 1)                                  # 等放開
feats.append(time.ticks_diff(t_up, t_down) / 1000)   # 按住時間（秒）
...
t_next = _wait(tap, 0, C.END_GAP_MS)                  # 等下一次按下
if t_next is None:
    return ('SHORT', taps)                            # 2 秒沒再按 → 下數不足
feats.append(time.ticks_diff(t_next, t_up) / 1000)   # 間隔時間（秒）""")
d.add_heading('5-2　LAB B 訓練模型（train_model.py，電腦）',3)
IMG('images/flowchart_lab_ab.png',13,'圖 4　LAB A 與 LAB B 程式流程圖')
P('主人與別人各保留 25% 當測試集（訓練時完全看不到），訓練集另外加入 100 筆亂敲的負樣本。9 個特徵各自正規化到 0~1 後，以二元交叉熵為損失函數、Adam 最佳化訓練 2000 週期，最後計算準確率、FAR、FRR 並匯出權重。')
CODE("""loss -= y * math.log(pc) + (1 - y) * math.log(1 - pc)   # 二元交叉熵
d_out = (p - y) / n                  # sigmoid + 交叉熵 的梯度剛好是 p - y
for j in range(HIDDEN):
    gW2[j][0] += h[j] * d_out
    d_h = (1 - h[j] * h[j]) * W2[j][0] * d_out           # tanh 的導數 1 - h²""")
d.add_heading('5-3　LAB C AI 密碼鎖（lab_c_lock.py + nn_model.py，D1 mini）',3)
IMG('images/flowchart_lab_c.png',9,'圖 5　LAB C 主程式流程圖')
CODE("""t0 = time.ticks_us()
p = nn_model.predict(r)                   # ← AI 判斷：主人機率
dt = time.ticks_diff(time.ticks_us(), t0)
if p >= C.THRESHOLD:
    hw.led.value(0); time.sleep_ms(1000); hw.led.value(1)   # 通過
else:
    hw.alarm(C.ALARM_MS)                                     # 警報 3 秒""")
P('完整原始碼見 d1mini/ 與 pc/ 資料夾，每段皆附中文註解。',size=10)
d.add_heading('六、系統運作說明',2)
TABLE([['情況','判斷方式','結果'],['敲的節奏像主人','主人機率 ≥ 0.5','LED 亮 1 秒，安靜不響'],['敲的節奏不像主人','主人機率 < 0.5','蜂鳴器高低音警報 3 秒'],['只敲幾下就停','2 秒內沒有再按','不必用 AI，直接警報']],[4.5,4.5,6])
BL(['開機（或在 Thonny 按 F5）後 LED 閃 2 下，表示準備好。每次按下按鈕時 LED 會亮，方便確認有按到。',
    'Shell 每次判斷都會印出「LOG,第幾次,主人機率,結果,推論時間」，可直接複製到測試紀錄。',
    '將程式另存為 main.py 並接行動電源，即可脫離電腦獨立運作。'])
P('〔在此貼上實際運作照片：主人通過（LED 亮）、別人警報，以及 Thonny Shell 畫面〕',color='C92A2A')
d.add_heading('七、測試結果',2)
d.add_heading('7-1　電腦端測試集（訓練時保留的資料）',3)
if SIMULATED: P('⚠ 以下為「模擬資料」的結果（程式依固定節奏加上隨機誤差產生主人與模仿者資料），只用來驗證程式流程；完成 LAB A 實測後請重跑 train_model.py，並以 results/ 中的新結果取代。',color='C92A2A',size=10)
IMG('results/rhythm_compare.png',13.5,'圖 6　主人與別人的平均敲擊節奏比較')
IMG('results/test_probability.png',13.5,'圖 7　電腦端測試集每一筆的主人機率；虛線右邊會被放行')
TABLE([['指標','計算','結果'],['準確率 Accuracy','（判斷對的筆數）÷ 全部',acc],['誤接受率 FAR','別人被放行 ÷ 別人總數',far],['誤拒絕率 FRR','主人被擋下 ÷ 主人總數',frr]],[4,6,6])
TABLE([['門檻','準確率','FAR','FRR']]+th_rows,[3,3,3,3])
P(f'分析：{"模擬" if SIMULATED else "實測"}結果的誤拒絕率 FRR 為 {frrp}、誤接受率 FAR 為 {farp}。FAR 越高代表模仿得很像的人越容易被放行。測試集筆數少，錯一筆就會讓比例變動很多，因此還需要實機測試。' + ('〔請依實測結果改寫〕' if SIMULATED else ''))
if L.HAS_LAB_C:
    d.add_heading('7-2　實機測試（D1 mini 即時判斷）',3)
    P(f'把模型放進 D1 mini 後，主人用平常的敲法敲 {L.N1} 次，再由看過示範的同學模仿敲 {L.N0} 次，門檻為 0.5。')
    TABLE([['指標','計算','結果'],
     ['準確率',f'（主人通過 {L.OWNER_PASS} + 別人被擋 {L.OTHERS_BLOCK}）÷ {L.N1+L.N0}',L.ACC],
     ['誤接受率 FAR',f'別人被放行 {L.OTHERS_PASS} ÷ {L.N0}',L.FAR],
     ['誤拒絕率 FRR',f'主人被擋下 {L.OWNER_BLOCK} ÷ {L.N1}',L.FRR],
     ['平均推論時間',f'{len(L.US)} 次判斷的平均',f'{L.MEAN_US/1000:.1f} ms']],[4,7,5])
    rows=[['門檻','FAR（別人被放行）','FRR（主人被擋下）']]
    for t in (0.5,0.7,0.9):
        fr,fa=L.at_threshold(t); rows.append([str(t),f'{fa} ÷ {L.N0} = {L.pct(fa,L.N0)}',f'{fr} ÷ {L.N1} = {L.pct(fr,L.N1)}'])
    P('用同一批實機紀錄的機率，換算不同門檻的結果：')
    TABLE(rows,[3,6,6])
    P(f'分析：主人大多能通過，但看過示範的模仿者有 {L.FAR} 被放行，和電腦端測試集的 FAR {farp} 差距很大。這表示目前的模型主要學到「節奏的形狀」，還不能可靠分辨是誰在敲。可能的原因是：訓練資料中的模仿者和主人差異較明顯，測試集又和訓練資料來自同一批錄製，所以電腦端的成績可能偏樂觀（尚未進一步驗證）。提高門檻也無法解決，因為多數模仿者的機率接近 1，主人反而更常被擋下。')
    P('適用範圍：本作品比較適合用來擋下不知道節奏的人；如果對方看過示範，目前的保護效果有限。不知道節奏的人亂敲時的擋下率，這次沒有實機測試，因此不列出數字。')
d.add_heading('八、分工表',2)
TABLE([['組員（學號 / 姓名）','負責工作','貢獻比例'],['〔　　　〕','接線、LAB A 資料蒐集',''],['〔　　　〕','LAB B 模型訓練與評估',''],['〔　　　〕','LAB C 實機測試、影片拍攝',''],['〔　　　〕','報告與簡報整理','']],[5,8,3])
d.add_heading('九、限制與未來改進',2)
BL(['看過示範的模仿者大多會被放行；下一步要蒐集更多「模仿得很像」的資料重新訓練，並由沒有參加錄製的人測試。',
    '資料量小（主人 30 筆、別人 45 筆），測試集只有十多筆，結果的變動會比較大；資料越多，評估越可靠。',
    '主人狀態不同（趕時間、手痠）時節奏會改變，可能被擋下；可以定期加入新資料重新訓練。',
    '可以改成「連續失敗 3 次才警報」或加入 OLED 顯示，提升使用體驗。',
    '本作品為課程原型，只用來示範 AI 分類，不是真正的安全門鎖。'])
d.save(R+'docs/D1mini_報告章節.docx'); print('ok')
