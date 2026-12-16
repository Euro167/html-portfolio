# 用法：python tools/make_test_record_xlsx.py（重跑 pc/train_model.py 後執行，會覆蓋 docs/ 內的檔案）
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+os.sep
SIMULATED='模擬資料' in open(R+'results/metrics.txt',encoding='utf-8').read()
wb=Workbook()
H=PatternFill('solid',fgColor='1F3A5F'); HF=Font(bold=True,color='FFFFFF')
S=PatternFill('solid',fgColor='FFF3BF'); thin=Side(style='thin',color='ADB5BD')
B=Border(left=thin,right=thin,top=thin,bottom=thin)
def header(ws,row,cols,widths):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        cell=ws.cell(row=row,column=i,value=c); cell.fill=H; cell.font=HF
        cell.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True); cell.border=B
        ws.column_dimensions[cell.column_letter].width=w
def body(ws,r0,r1,ncol):
    for r in range(r0,r1+1):
        for c in range(1,ncol+1):
            x=ws.cell(row=r,column=c); x.border=B; x.alignment=Alignment(vertical='center',wrap_text=True)
# 1 功能測試
ws=wb.active; ws.title='功能測試'
ws['A1']='D1 mini AI 敲擊節奏密碼鎖－功能測試紀錄'; ws['A1'].font=Font(bold=True,size=14)
ws['A2']='測試日期：　　　　　測試人員：　　　　　韌體：MicroPython ESP8266 v1.14　　黃底欄位請依實測填寫'
header(ws,4,['編號','測試項目','測試條件 / 步驟','預期結果','實際結果','結果','備註'],[7,16,38,34,30,9,20])
cases=[
('TC01','Thonny 連線',"USB 接上 D1 mini，Shell 輸入 print('hello')",'Shell 回應 hello'),
('TC02','按鈕接線',"Shell 執行 b = Pin(12, Pin.IN, Pin.PULL_UP)，按住/放開時輸入 b.value()",'按住 0、放開 1（D7 功能鍵同樣測試）'),
('TC03','蜂鳴器',"Shell 執行 import hw; hw.tone(1000, 500)",'蜂鳴器響 0.5 秒'),
('TC04','LED 回饋','執行 lab_a_collect.py，按住敲擊鍵','按住時內建 LED 亮，放開熄滅'),
('TC05','資料記錄','輸入標籤 1，敲 5 下','Shell 顯示「第 1 筆已存」與 9 個時間'),
('TC06','下數不足','只敲 3 下後停 2 秒以上','顯示「只敲了 3 下，這次不存」並短嗶一聲'),
('TC07','結束蒐集','按功能鍵','顯示本輪筆數與主人/別人總筆數後結束'),
('TC08','資料下載','Thonny 檔案窗格下載 taps.csv','電腦取得 label + 9 欄時間的 CSV'),
('TC09','模型訓練','本機 Python 3 執行 train_model.py','產生 model_params.py 與 results/；顯示準確率、FAR、FRR'),
('TC10','板上推論一致','上傳後在 Shell 以 metrics.txt 中「主人平均節奏」呼叫 nn_model.predict()','與電腦端機率差 < 0.001'),
('TC11','主人通過','主人用正常敲法敲 20 次（記錄在「實機辨識」表）','大部分顯示 PASS，LED 亮 1 秒、不響'),
('TC12','模仿者被擋','同學看示範後模仿敲 20 次','大部分顯示 ALARM，蜂鳴器響 3 秒'),
('TC13','亂敲被擋','隨便敲 5 下 10 次','全部或幾乎全部 ALARM'),
('TC14','下數不對','敲 3 下就停','顯示 SHORT 並警報'),
('TC15','推論時間','查看 LOG 最後一欄 infer_us','記錄一次預測所需微秒數'),
('TC16','獨立供電','存為 main.py，改接行動電源','開機 LED 閃 2 下，可正常判斷'),
]
for i,c in enumerate(cases,5):
    for j,v in enumerate(c,1): ws.cell(row=i,column=j,value=v)
    for j in (5,6,7): ws.cell(row=i,column=j).fill=S
end=4+len(cases); body(ws,5,end,7)
dv=DataValidation(type='list',formula1='"通過,未通過,未測"',allow_blank=True); ws.add_data_validation(dv); dv.add(f'F5:F{end}')
ws.freeze_panes='A5'
# 2 實機辨識
ws2=wb.create_sheet('實機辨識')
ws2['A1']='實機辨識紀錄（把 Shell 的 LOG 行貼進來，或手動填寫）'; ws2['A1'].font=Font(bold=True,size=14)
ws2['A2']='「實際是誰」填 主人 / 別人；「AI 結果」填 PASS / ALARM / SHORT。判斷正確與統計自動計算。'
header(ws2,4,['#','敲的人','實際是誰','主人機率','AI 結果','推論時間 (us)','判斷正確?'],[5,14,11,11,11,14,11])
N=60
for r in range(5,5+N):
    ws2.cell(row=r,column=1,value=r-4)
    for c in (2,3,4,5,6): ws2.cell(row=r,column=c).fill=S
    ws2.cell(row=r,column=7,value=f'=IF(OR(C{r}="",E{r}=""),"",IF((C{r}="主人")=(E{r}="PASS"),"✔","✘"))')
end2=4+N; body(ws2,5,end2,7)
dv2=DataValidation(type='list',formula1='"主人,別人"',allow_blank=True); ws2.add_data_validation(dv2); dv2.add(f'C5:C{end2}')
dv3=DataValidation(type='list',formula1='"PASS,ALARM,SHORT"',allow_blank=True); ws2.add_data_validation(dv3); dv3.add(f'E5:E{end2}')
rng=lambda col: f'{col}5:{col}{end2}'
stats=[('主人測試次數',f'=COUNTIF({rng("C")},"主人")','0'),
 ('別人測試次數',f'=COUNTIF({rng("C")},"別人")','0'),
 ('準確率',f'=IFERROR(COUNTIF({rng("G")},"✔")/COUNTA({rng("E")}),"")','0.0%'),
 ('誤拒絕率 FRR（主人被擋）',f'=IFERROR(COUNTIFS({rng("C")},"主人",{rng("E")},"<>PASS")/COUNTIF({rng("C")},"主人"),"")','0.0%'),
 ('誤接受率 FAR（別人被放行）',f'=IFERROR(COUNTIFS({rng("C")},"別人",{rng("E")},"PASS")/COUNTIF({rng("C")},"別人"),"")','0.0%'),
 ('平均推論時間 (us)',f'=IFERROR(AVERAGE({rng("F")}),"")','0')]
for k,(lab,f,fmt) in enumerate(stats):
    r=end2+2+k; ws2.cell(row=r,column=2,value=lab).font=Font(bold=True)
    c=ws2.cell(row=r,column=4,value=f); c.font=Font(bold=True); c.number_format=fmt
ws2.freeze_panes='A5'
# 3 模型評估
ws3=wb.create_sheet('模型評估_模擬資料' if SIMULATED else '模型評估')
ws3['A1']='模型評估（⚠ 目前為模擬資料結果，完成實測後請重跑 train_model.py 並更新本表）' if SIMULATED else '模型評估（實測資料，由 train_model.py 產生）'; ws3['A1'].font=Font(bold=True,size=12,color='C92A2A' if SIMULATED else '1F3A5F')
txt=open(R+'results/metrics.txt',encoding='utf-8').read().splitlines()
for i,l in enumerate(txt,3): ws3.cell(row=i,column=1,value=l).font=Font(name='Consolas')
r0=4+len(txt)
rows=list(csv.reader(open(R+'results/test_predictions.csv',encoding='utf-8')))
header(ws3,r0,rows[0],[70]+[9]*(len(rows[0])-1))
for i,row in enumerate(rows[1:],r0+1):
    for j,v in enumerate(row,1): ws3.cell(row=i,column=j,value=float(v))
body(ws3,r0+1,r0+len(rows)-1,len(rows[0]))
wb.save(R+'docs/測試紀錄.xlsx'); print('ok')
