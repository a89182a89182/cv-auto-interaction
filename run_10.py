from botlib.config import NUM, HIGH, ID_SIM, FORCE_EVERY, ERROR_LIMIT, GMAIL_USER, GMAIL_APP_PASSWORD, TO_EMAIL
from botlib.log_utils import setup_logging, log_print
from botlib.adb_utils import get_connected_devices, tap, swipe, screenshot
from botlib.vision import size_modified, match_one, calculated, frame_signature
from botlib.notify import send_gmail
import cv2
from collections import deque
from datetime import datetime
from pathlib import Path
import os
import time

HEARTBEAT = Path("heartbeat.txt")
last_hb = 0

def beat():
    global last_hb
    now = time.time()
    if now - last_hb >= 5:  # 每 5 秒寫一次
        HEARTBEAT.write_text(str(now), encoding="utf-8")
        last_hb = now


def main(device_serial: str):
    賽季list = [0,4,5,6,7,8,5,9,10]
    跳出_list =[1,2,3,11]
    經驗 = False
    switch  = False
    賽季中 = True
    click = True
    last_sig = None

    參考數 = 40
    same_count = 0
    目前次數 = 0
    重開次數 = 0
    嘗試次數 = 0
    經驗重刷次數 = 0
    防卡機 = 0
    step = 14
    alert_sent = False  # ✅ 你原本漏了
    start_ts = time.time()
    last_trigger_ts = None
    intervals = deque(maxlen=200)

    img, width, height = screenshot(device_serial)
    templates = size_modified(width, height, NUM)  # ✅ 你 vision.py 需要 num

    while True:
        beat()

        loop_start = time.time()

        # ✅ 每輪只截一次圖
        img, width, height = screenshot(device_serial)
        screenshot_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        sig = frame_signature(screenshot_gray)

        if last_sig is not None and abs(sig - last_sig) < 1:
            same_count += 1
            if same_count < FORCE_EVERY:
                time.sleep(0.05)
                continue
        else:
            same_count = 0

        last_sig = sig

        target_list = 賽季list if 賽季中 else 跳出_list

        matched = False
        if 經驗:
            防卡機 += 1
            if 防卡機 < 100:
                if switch:
                    switch = False
                    step +=1
                else:
                    print("step  ", step)
                    template = templates[step]  # 注意 index
                    max_val, max_loc = match_one(screenshot_gray, template)
                    if step == 20:
                        經驗 = False
                        if max_val > HIGH:
                            # 對模擬器按圖片的中心點位置
                            point = calculated(max_loc, template.shape)
                            x_center = point['x']['center']
                            y_center = point['y']['center']
                            tap(device_serial, x_center, y_center)
                            經驗重刷次數 += 1
                            step = 14
                            嘗試次數 = 0
                            防卡機 = 0
                    else:
                        if max_val > HIGH:
                            switch = True
                            # 對模擬器按圖片的中心點位置
                            point = calculated(max_loc, template.shape)
                            x_center = point['x']['center']
                            y_center = point['y']['center']
                            tap(device_serial, x_center, y_center)
            else:
                switch = False
                經驗 = False
                防卡機 =0
                step=14
        else:
            for i in target_list:
                參考數 += 1
                template = templates[i]
                max_val, max_loc = match_one(screenshot_gray, template)
                # print("賽季中:", 賽季中, "編號:", i,"重開次數:",重開次數,"目前次數:",目前次數,"平均多久跑一次；",avg_dt)

                if i == 0:
                    if max_val > HIGH:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] + int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] - int(template.shape[0] * 2 / 5)
                        tap(device_serial, x_center, y_center)
                        y_center = point['y']['center'] + int(template.shape[0] * 2 / 5)
                        tap(device_serial, x_center, y_center)
                        嘗試次數 = 0
                        matched = True
                        break
                    else:
                        if click:
                            tap(device_serial, 800, 1800)
                            time.sleep(0.2)
                        img, width, height = screenshot(device_serial)
                        screenshot_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                        max_val, max_loc = match_one(screenshot_gray, template)

                        if max_val > HIGH:
                            point = calculated(max_loc, template.shape)
                            x_center = point['x']['center'] + int(template.shape[1] * 2 / 5)
                            y_center = point['y']['center'] - int(template.shape[0] * 2 / 5)
                            tap(device_serial, x_center, y_center)
                            y_center = point['y']['center'] + int(template.shape[0] * 2 / 5)
                            tap(device_serial, x_center, y_center)
                            嘗試次數 = 0
                            matched = True
                            break

                elif i == 3:
                    if max_val > HIGH:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] - int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] + int(template.shape[0] * 1 / 5)
                        tap(device_serial, x_center, y_center)
                        賽季中 = True
                        重開次數 += 1
                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 6:
                    if max_val > 0.9:
                        x1, y1 = 30, 200
                        x2, y2 = x1, y1 + 975
                        for _ in range(3):
                            swipe(device_serial, x1, y1, x2, y2, duration_ms=800, delay=0.1)
                            time.sleep(3.5)
                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 7:
                    if max_val > HIGH:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] + int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] + int(template.shape[0] * 1 / 5)
                        tap(device_serial, x_center, y_center)

                        click = True
                        目前次數 += 1
                        time.sleep(2)

                        now = time.time()
                        prev = last_trigger_ts
                        last_trigger_ts = now

                        if prev is None:
                            log_print(f"{datetime.now()} 第一次觸發（開始後 {(now - start_ts) / 60:.2f} 分鐘）")
                        else:
                            dt = now - prev
                            intervals.append(dt)

                            avg_dt = sum(intervals) / len(intervals)
                            log_print(
                                f"{datetime.now()} 重開次數:{重開次數} 目前次數:{目前次數} 經驗重刷次數:{經驗重刷次數} "
                                f"本次間隔={dt:.1f}s 平均={avg_dt / 60:.2f}m "
                                f"min={min(intervals) / 60:.2f}m max={max(intervals) / 60:.2f}m"
                            )
                            # 🔥 每 15 次重啟一次
                            if 目前次數 % 15 == 0:
                                print("🔄 達到 15 次，準備重啟模擬器")
                                raise SystemExit("正常輪替重啟")  # 交給 watchdog 處理

                            if dt > 540:
                                print(f"⚠️ 本次間隔 {dt:.1f}s 超過 540s，準備重啟")
                                # 安全退出
                                raise SystemExit("觸發間隔過長，自動重啟")

                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 8:
                    if max_val > 0.96 and 參考數 > 30:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] + int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] + int(template.shape[0] * 1 / 5)
                        tap(device_serial, x_center, y_center)
                        click = False
                        參考數 = 0
                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 9:
                    if max_val > HIGH:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] - int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] + int(template.shape[0] * 1 / 5)
                        tap(device_serial, x_center, y_center)
                        賽季中 = False
                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 11 :
                    if max_val > HIGH and 嘗試次數 > 500:
                        point = calculated(max_loc, template.shape)
                        x_center = point['x']['center'] - int(template.shape[1] * 2 / 5)
                        y_center = point['y']['center'] + int(template.shape[0] * 1 / 5)
                        tap(device_serial, x_center, y_center)
                        嘗試次數 = 0
                        matched = True
                        break

                elif i == 6:
                    if max_val > 0.9:
                        x1, y1 = 30, 200
                        x2, y2 = x1, y1 + 1050
                        for _ in range(3):
                            swipe(device_serial, x1, y1, x2, y2, duration_ms=800, delay=0.1)
                            time.sleep(3.5)
                        嘗試次數 = 0
                        matched = True
                        break

                # elif i == 13:
                #     if max_val > 0.9:
                #         經驗 = True
                #         嘗試次數 = 0
                #         break

                else:
                    if max_val > HIGH:
                        point = calculated(max_loc, template.shape)
                        tap(device_serial, point['x']['center'], point['y']['center'])
                        嘗試次數 = 0
                        matched = True
                        break

                # ✅ 只有「沒匹配到任何模板」才走這段「點三下/累加錯誤」
                if not matched:
                    if 賽季中:
                        alert_sent = False
                        if click:
                            tap(device_serial, 800, 1800)
                            time.sleep(0.05)
                            tap(device_serial, 800, 1800)

                            嘗試次數 += 1
                        if 嘗試次數 > 1000:
                            賽季中 = False
                    else:
                        嘗試次數 += 1
                        if 嘗試次數 >= ERROR_LIMIT and not alert_sent:
                            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            send_gmail(
                                GMAIL_USER, GMAIL_APP_PASSWORD, TO_EMAIL,
                                subject="⚠️ 腳本警告：錯誤次數達上限",
                                body=f"嘗試錯誤已達 {嘗試次數} 次。\n時間：{ts}"
                            )
                            alert_sent = True
                            嘗試次數=0
                            賽季中=True

        loop_sec = time.time() - loop_start
        # 你要的話可以 print(loop_sec)



if __name__ == '__main__':
    setup_logging("run10_log.txt")   # ← 放這裡

    device = f"emulator-{ID_SIM}"
    connected = get_connected_devices()
    print("devices:", connected)
    main(device)