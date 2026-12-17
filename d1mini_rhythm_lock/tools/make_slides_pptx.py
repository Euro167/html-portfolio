# 用法：python tools/make_slides_pptx.py（重跑 pc/train_model.py 後執行，會覆蓋 docs/ 內的檔案）
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from PIL import Image
import re
import os
import lab_c_results as L
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+os.sep
SIMULATED='模擬資料' in open(R+'results/metrics.txt',encoding='utf-8').read()
prs=Presentation(); prs.slide_width=Cm(33.867); prs.slide_height=Cm(19.05)
W,H=prs.slide_width,prs.slide_height
NAVY=RGBColor(0x1F,0x3A,0x5F); GRAY=RGBColor(0x49,0x50,0x57); RED=RGBColor(0xC9,0x2A,0x2A); GREEN=RGBColor(0x2B,0x8A,0x3E)
FONT='Microsoft JhengHei'
def tb(s,x,y,w,h,lines,size=16,color=GRAY,bold=False,align=None):
    t=s.shapes.add_textbox(x,y,w,h); tf=t.text_frame; tf.word_wrap=True
    for i,l in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        if isinstance(l,tuple): txt,kw=l
        else: txt,kw=l,{}
        r=p.add_run(); r.text=txt; r.font.name=FONT; r.font.size=Pt(kw.get('size',size))
        r.font.bold=kw.get('bold',bold); r.font.color.rgb=kw.get('color',color)
        p.space_after=Pt(kw.get('after',6))
        if align: p.alignment=align
    return t
def slide(title,n):
    s=prs.slides.add_slide(prs.slide_layouts[6])
    bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,W,Cm(2.4)); bar.fill.solid(); bar.fill.fore_color.rgb=NAVY; bar.line.fill.background()
    tb(s,Cm(1.2),Cm(0.45),Cm(28),Cm(1.6),[title],size=26,color=RGBColor(255,255,255),bold=True)
    tb(s,Cm(27),Cm(0.75),Cm(6),Cm(1),['D1 mini × Python ML LAB'],size=11,color=RGBColor(0xCF,0xE2,0xFF),align=PP_ALIGN.RIGHT)
    tb(s,Cm(31.5),Cm(17.9),Cm(2),Cm(0.9),[str(n)],size=11,align=PP_ALIGN.RIGHT)
    return s
def pic(s,f,x,y,w=None,h=None):
    im=Image.open(R+f); ar=im.height/im.width
    if w and h:
        if w*ar>h: w=int(h/ar)
        else: h=int(w*ar)
    return s.shapes.add_picture(R+f,x,y,width=w,height=None if w else h)
def box(s,x,y,w,h,fill,lines,size=15):
    b=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,x,y,w,h); b.fill.solid(); b.fill.fore_color.rgb=fill; b.line.fill.background()
    b.adjustments[0]=0.08
    tf=b.text_frame; tf.word_wrap=True; tf.margin_left=tf.margin_right=Cm(0.5)
    for i,l in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        txt,kw=(l if isinstance(l,tuple) else (l,{}))
        r=p.add_run(); r.text=txt; r.font.name=FONT; r.font.size=Pt(kw.get('size',size)); r.font.bold=kw.get('bold',False)
        r.font.color.rgb=kw.get('color',RGBColor(0x21,0x25,0x29)); p.space_after=Pt(4)
    return b

M=open(R+'results/metrics.txt',encoding='utf-8').read()
acc=re.search(r'準確率 Accuracy\s*=.*= ([\d.]+%)',M).group(1)
far=re.search(r'FAR（別人被放行）= .*= ([\d.]+%)',M).group(1)
frr=re.search(r'FRR（主人被擋下）= .*= ([\d.]+%)',M).group(1)
SIM=('※ 目前為模擬資料結果，實測後更新',{'size':12,'color':RED}) if SIMULATED else ('※ 使用 D1 mini 實際蒐集的資料',{'size':12,'color':GRAY})

s=slide('D1 mini LAB：AI 敲擊節奏密碼鎖',1)
tb(s,Cm(1.2),Cm(3.0),Cm(19),Cm(1.2),[('為什麼要做？',{'size':22,'bold':True,'color':NAVY})])
tb(s,Cm(1.2),Cm(4.3),Cm(19),Cm(6),[
 '按鍵密碼只看「按了什麼」，被偷看就沒用了',
 '但每個人敲按鈕的習慣不同：按多久、隔多久',
 '想驗證：「怎麼敲」能不能當作第二層保護？'],size=17)
tb(s,Cm(1.2),Cm(9.4),Cm(19),Cm(1.2),[('我們的做法',{'size':22,'bold':True,'color':NAVY})])
tb(s,Cm(1.2),Cm(10.7),Cm(19),Cm(7),[
 '記錄敲 5 下的 9 個時間 → 神經網路判斷是不是主人',
 '像主人：沒事，LED 亮一下；不像：蜂鳴器警報',
 '模型在 D1 mini 上執行，不用網路',
 '只用 D1 mini、2 個按鈕、1 個蜂鳴器'],size=17)
box(s,Cm(21.3),Cm(3.4),Cm(11.3),Cm(4.0),RGBColor(0xD3,0xF9,0xD8),[('電腦端測試集準確率',{'size':15}),(acc,{'size':40,'bold':True,'color':GREEN})])
box(s,Cm(21.3),Cm(7.8),Cm(5.4),Cm(3.8),RGBColor(0xF1,0xF3,0xF5),[('實機：主人被擋' if L.HAS_LAB_C else '主人被擋',{'size':13}),(L.FRR if L.HAS_LAB_C else frr,{'size':28,'bold':True,'color':GRAY})])
box(s,Cm(27.2),Cm(7.8),Cm(5.4),Cm(3.8),RGBColor(0xFF,0xE3,0xE3),[('實機：模仿者被放行' if L.HAS_LAB_C else '別人被放行',{'size':13}),(L.FAR if L.HAS_LAB_C else far,{'size':28,'bold':True,'color':RED})])
tb(s,Cm(21.3),Cm(12.0),Cm(11.3),Cm(4),[SIM,('程式可在 Thonny 執行：D1 mini（MicroPython）＋ 電腦（Python 3）',{'size':13})])

s=slide('系統架構與接線',2)
pic(s,'images/system_architecture.png',Cm(1),Cm(3.0),w=Cm(31.8))
pic(s,'images/wiring.png',Cm(0.6),Cm(9.0),h=Cm(9.6))
tb(s,Cm(20.8),Cm(9.4),Cm(12.4),Cm(9),[
 ('硬體',{'bold':True,'color':NAVY,'size':17}),
 'D1 mini、按鈕 ×2、無源蜂鳴器',
 '內建 LED：按下時亮、通過時亮 1 秒',
 ('軟體',{'bold':True,'color':NAVY,'size':17}),
 'MicroPython：記錄節奏、推論、警報',
 'Python 3：訓練神經網路（不用裝套件）',
 ('特徵',{'bold':True,'color':NAVY,'size':17}),
 '5 次按住 + 4 次間隔 = 9 個時間'],size=15)

s=slide('機器學習流程：蒐集 → 訓練 → 部署',3)
pic(s,'images/workflow.png',Cm(1.2),Cm(3.0),w=Cm(15))
tb(s,Cm(1.2),Cm(7.0),Cm(15),Cm(11),[
 ('LAB A　蒐集資料',{'bold':True,'color':NAVY,'size':16}),
 '主人敲 30 次；別人模仿敲 45 次',
 ('LAB B　訓練模型',{'bold':True,'color':NAVY,'size':16}),
 '9→8→1 分類神經網路（tanh / sigmoid）',
 '二元交叉熵 + Adam，2000 週期',
 '自動加 100 筆亂敲資料，讓模型更嚴格',
 ('LAB C　邊緣 AI',{'bold':True,'color':NAVY,'size':16}),
 '89 個參數匯出成 model_params.py，D1 mini 直接判斷'],size=14)
pic(s,'results/rhythm_compare.png',Cm(16.8),Cm(3.0),w=Cm(16.3))
tb(s,Cm(16.8),Cm(11.2),Cm(16.3),Cm(6),[
 ('主人與別人的平均敲擊節奏比較',{'bold':True,'size':15}),
 ('→ 神經網路綜合 9 個時間一起判斷，而不是只看平均',{'size':14}),
 SIM])

s=slide('實際運作與測試結果',4)
pic(s,'images/flowchart_lab_c.png',Cm(0.6),Cm(2.9),h=Cm(14.2))
pic(s,'results/test_probability.png',Cm(10.2),Cm(2.9),w=Cm(13.2))
tb(s,Cm(10.2),Cm(9.2),Cm(13.2),Cm(9),([
 ('電腦端測試集（上圖）',{'bold':True,'color':NAVY,'size':14}),
 f'準確率 {acc}　FRR {frr}　FAR {far}',
 (f'實機測試（主人 {L.N1} 次、模仿者 {L.N0} 次）',{'bold':True,'color':NAVY,'size':14}),
 (f'主人被擋 FRR = {L.OWNER_BLOCK}/{L.N1} = {L.FRR}',{'bold':True}),
 (f'模仿者被放行 FAR = {L.OTHERS_PASS}/{L.N0} = {L.FAR}',{'bold':True,'color':RED}),
 '→ 認得節奏，但還分不出看過示範的模仿者',
 '→ 提高門檻無效，需補更像的模仿資料再訓練',
 f'平均推論時間 {L.MEAN_US/1000:.1f} ms，不用網路',
 SIM] if L.HAS_LAB_C else [
 (f'準確率 {acc}　FRR（主人被擋）{frr}　FAR（別人被放行）{far}',{'bold':True,'size':14}),
 'FAR 高 = 模仿者容易被放行 → 改善方式：',
 '　多蒐集模仿資料、主人敲法一致、提高門檻',
 'Shell 每次輸出 LOG（機率、結果、推論時間）',
 '存成 main.py + 行動電源 → 脫離電腦運作',
 SIM]),size=13)
for k,lab in enumerate(['照片：接線實體','照片：主人通過（LED 亮）','照片：別人警報 / Shell 畫面']):
    b=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Cm(24.0),Cm(3.0+k*5.2),Cm(9.2),Cm(4.7)); b.fill.solid(); b.fill.fore_color.rgb=RGBColor(0xF1,0xF3,0xF5)
    b.line.color.rgb=RGBColor(0xAD,0xB5,0xBD); b.line.dash_style=4
    tf=b.text_frame; tf.text=lab; r=tf.paragraphs[0].runs[0]; r.font.size=Pt(14); r.font.color.rgb=GRAY; r.font.name=FONT; tf.paragraphs[0].alignment=PP_ALIGN.CENTER
prs.save(R+'docs/D1mini_簡報.pptx'); print('ok')
