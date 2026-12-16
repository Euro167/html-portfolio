# =============================================================
#  LAB C：邊緣 AI 嬰兒洗澡水溫監測器（在 D1 mini 上執行）
#  -------------------------------------------------------------
#  1. 每 10 ms 讀一次 A0，累積 20 筆取平均（不阻塞 LED 閃爍）
#  2. 平均 ADC 值送進 D1 mini 上的神經網路 → 預測溫度
#  3. 依溫度判斷狀態：太冷 / 適溫 / 太燙
#       適溫：LED 恆亮   太冷：LED 慢閃(1 秒)   太燙：LED 快閃(0.15 秒)
#  4. 伺服馬達當「溫度指針」，指出目前溫度
#  5. （選用）USE_MQTT=True 時，把溫度上傳 Adafruit IO 給手機看
#  Shell 會印出「LOG,秒,ADC,溫度,狀態」，可直接複製成測試紀錄 CSV。
#  想不接電腦也能自動執行：把本檔另存到 D1 mini，檔名改成 main.py。
# =============================================================
from machine import Pin, PWM, ADC
import time
import config as C
import nn_model

# ---------- 硬體初始化 ----------
adc = ADC(0)
led = Pin(C.LED_PIN, Pin.OUT)
led.value(1)                               # 內建 LED：1 = 熄滅
servo = PWM(Pin(C.SERVO_PIN), freq=50)     # 伺服馬達使用 50Hz 脈衝


def servo_angle(deg):
    """0~180 度 → 0.5~2.5 ms 脈衝。ESP8266 duty 範圍 0~1023（週期 20 ms）"""
    deg = max(0, min(180, deg))
    servo.duty(int(26 + deg * (128 - 26) / 180))


def temp_to_angle(t):
    """溫度越高，指針越往右（角度越小）"""
    ratio = (t - C.DIAL_MIN) / (C.DIAL_MAX - C.DIAL_MIN)
    ratio = max(0.0, min(1.0, ratio))
    return int(180 - ratio * 180)


def get_state(t):
    if t < C.SAFE_LOW:
        return 'COLD'
    if t > C.SAFE_HIGH:
        return 'HOT'
    return 'OK'


STATE_TEXT = {'COLD': '太冷', 'OK': '適溫', 'HOT': '太燙'}
BLINK_MS = {'COLD': 1000, 'HOT': 150}      # 適溫不閃爍（恆亮）

# ---------- （選用）連上 Wi-Fi 與 MQTT ----------
client = None
topic = None
if C.USE_MQTT:
    try:
        import network
        import ubinascii
        import machine
        from umqtt.robust import MQTTClient
        sta = network.WLAN(network.STA_IF)
        sta.active(True)
        sta.connect(C.WIFI_SSID, C.WIFI_PASS)
        t0 = time.time()
        while not sta.isconnected():
            if time.time() - t0 > 15:      # 15 秒連不上就改離線模式
                raise OSError('Wi-Fi 連線逾時')
            time.sleep_ms(200)
        print('Wi-Fi 已連線', sta.ifconfig()[0])
        client = MQTTClient(client_id=ubinascii.hexlify(machine.unique_id()),
                            server='io.adafruit.com',
                            user=C.AIO_USER, password=C.AIO_KEY)
        client.connect()
        topic = C.AIO_USER.encode() + b'/feeds/' + C.AIO_FEED.encode()
        print('MQTT 連線成功，Feed =', C.AIO_FEED)
    except Exception as e:
        client = None
        print('雲端連線失敗，改為離線模式：', e)

# ---------- 主迴圈 ----------
print('=== 邊緣 AI 水溫監測器啟動（適溫 {}~{}°C）==='.format(C.SAFE_LOW, C.SAFE_HIGH))
print('LOG,time_s,adc,pred_c,state,狀態')

start = time.ticks_ms()
acc, n = 0, 0                 # ADC 累加值與筆數
temp_ema = None               # 指數移動平均後的溫度
state = 'OK'
last_angle = -99
last_print = 0
last_blink = 0
led_on = False
last_pub_t = -999
last_pub_val = None

while True:
    now = time.ticks_ms()

    # (1) 每圈讀一筆 ADC，湊滿 ADC_SAMPLES 筆再做預測
    acc += adc.read()
    n += 1
    if n >= C.ADC_SAMPLES:
        adc_avg = acc / n
        acc, n = 0, 0

        # (2) 神經網路預測溫度，再用移動平均讓數字更穩
        t_pred = nn_model.predict(adc_avg)
        temp_ema = t_pred if temp_ema is None else 0.7 * temp_ema + 0.3 * t_pred
        state = get_state(temp_ema)

        # (3) 伺服指針：角度變化 2 度以上才轉，避免抖動
        ang = temp_to_angle(temp_ema)
        if abs(ang - last_angle) >= 2:
            servo_angle(ang)
            last_angle = ang

        # (4) 每 LOOP_MS 印一次紀錄
        if time.ticks_diff(now, last_print) >= C.LOOP_MS:
            last_print = now
            sec = time.ticks_diff(now, start) / 1000
            print('LOG,{:.1f},{:.1f},{:.2f},{},{}'.format(
                sec, adc_avg, temp_ema, state, STATE_TEXT[state]))

        # (5) 上傳雲端：間隔夠久且數值有變才送，送失敗也不影響本機運作
        if client is not None:
            sec_now = time.time()
            changed = last_pub_val is None or abs(temp_ema - last_pub_val) >= 0.2
            if sec_now - last_pub_t >= C.MQTT_PERIOD_S and changed:
                try:
                    client.publish(topic, '{:.1f}'.format(temp_ema))
                    last_pub_t, last_pub_val = sec_now, temp_ema
                except Exception as e:
                    print('上傳失敗：', e)

    # (6) LED 狀態燈（不阻塞，所以閃爍不受預測影響）
    if state == 'OK':
        led.value(0)                       # 恆亮
        led_on = True
    elif time.ticks_diff(now, last_blink) >= BLINK_MS[state]:
        last_blink = now
        led_on = not led_on
        led.value(0 if led_on else 1)

    time.sleep_ms(10)
