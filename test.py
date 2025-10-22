import cv2
import numpy as np
import time
import tkinter as tk
from tkinter import simpledialog
from ultralytics import YOLO
from pyniryo import NiryoRobot
from tkinter import simpledialog, messagebox
import sys
import json
import requests



if len(sys.argv) < 2:
    print("❌ 錯誤：未提供模式參數")
    sys.exit(1)

mode = sys.argv[1]
if mode not in ["4軸", "6軸"]:
    print(f"❌ 模式錯誤：{mode}")
    sys.exit(1)

print(f"✅ 選擇模式：{mode}")

# --- 啟動等待畫面 ---
loading_root = tk.Tk()
loading_root.title("系統啟動中")
loading_root.geometry("300x100")
loading_label = tk.Label(loading_root, text="🔄 系統初始化中，請稍候...", font=("Arial", 12))
loading_label.pack(pady=20)
loading_root.update()


positions_4axis = {
    "Propeller": [[0.582, (-0.531), (-0.702), (-0.052), (-0.385), (-0.066)],
                  [2.451, (-0.511), (-0.793), (-0.127), (-0.288), 0.272],
                  [1.865,(-1.432) , 1.167, 0.026, (-0.982), (-1.816)],
                  [1.208, (-1.415), 1.07, 0.12,(-0.976) ,(-1.469) ]],
                    
    "Engine": [
        [0.769, (-0.429), (-1.008), (-0.089), (-0.134), 0.89],
        [2.188, (-0.588), (-0.651), 0.081, (-0.35), 0.196],
        [1.786, (-1.406), 0.998, 0.008, (-1.121), 0.077],
        [1.197, (-1.14), 0.498,(-0.129) , (-0.89), 0.433]],
    "esc": [
        [0.769, (-0.682), (-0.449),0.04 ,(-0.486) , (-0.109)],
        [2.157, (-0.435), (-1.008), (-0.159), (-0.15), (-0.276)],
        [1.941,(-1.166) ,0.539 ,0.026 ,(-1.017) ,0.73 ],
        [1.398,(-1.252) ,0.701 ,(-0.156) , (-0.732), 0.758]
    ],
    "frame": [
        [1.112, (-0.584), (-0.66), 0.042, (-0.359), 1.918],
        [1.823, (-0.553), (-0.726), 0.121, (-0.288), (-2.227)],
        [1.739, (-0.935), 0.072, 0.04, (-0.767), (-0.541)],
        [1.351, (-0.926), 0.06, (-0.067), (-0.716), 0.612]
    ],
     "frame1": [
        [0.809, (-1.069), (0.339), 0.038, (-0.881), 0.773],
        [2.27, (-0.952), (0.116), 0.029, (-0.706), (-0.865)]
       
    ]
}

positions_6axis = {
    "Propeller": [
        [1.284, (-1.3), 0.804, (-0.304), (-0.598), 2.151],
        [0.786, -0.876, -0.022, 0.466, -0.45, 1.999],  # 這裡補上逗號
        [0.517, (-0.488), (-0.843), 0.054, (-0.247), (-0.264)],
        [2.453, (-0.41), (-0.889), 0.037, (-0.324), 0.187],
        [2.24, (-0.876), 0.007, (-0.018), (-0.721), 0.707],
        [1.807, (-1.456), 1.158, (-0.024), (-1.051), (-1.85)]
    ],
    "Engine": [
        [1.357, (-1.279), 0.843, (-0.09), (-0.841), 2.005],
        [1.024, -0.919, 0.111, -0.25, -0.672, 2.007],  # 這裡補上逗號
        [0.736, (-0.473), (-0.784), 0.137, (-0.298), 0.327],
        [2.256, (-0.466), (-0.82), 0.043, (-0.376), 0.715],
        [2.077, (-0.9), 0.001, 0.048, (-0.689), (-0.172)],
        [1.714, (-1.369), 0.945, 0.066, -1.114, (-0.344)]
    ],
    "esc": [
        [1.262, (-1.176), 0.628, (-0.179), (-0.801), 1.895],
        [0.906, -0.813, -0.161, -0.155, -0.568, 0.572],  # 這裡補上逗號
        [0.791, (-0.487), (-0.767), (-0.235), (-0.374), 0.853],
        [2.272, (-0.373), (-1.026), (-0.008), (-0.296), (-0.184)],
        [2.176, (-0.714), (-0.29), (-0.04), (-0.56), (-1.4)],
        [1.841, (-1.191), 0.61, (-0.103), (-0.933), (-0.143)]
    ],
    "frame": [
        [1.336, (-0.937), 0.067, (-0.001), (-0.71), 0.272],
        [1.186, -0.755, -0.284, -0.055, -0.568, 1.335],  # 這裡補上逗號
        [1.168, (-0.517), (-0.792), (-0.207), (-0.204), 2.336],
        [1.877, (-0.467), (-0.848), (-0.244), (-0.216), (-1.804)],
        [1.873, (-0.691), (-0.357), (-0.008), (-0.542), (-1.241)],
        [1.721, (-0.913), 0.036, (-0.143), (-0.683), (-0.207)]
    ],
     "frame1": [
        [1.552, (-1.478), (1.11), 0.014, (-0.828), 0.051],
        [1.488, (-0.323), (-1.057), 0.015, (-0.146), (-0.021)]
    ]
}
# --- 載入攝影機與模型 ---
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

robot = NiryoRobot("10.10.10.10")  # 改成你的 IP
model = YOLO("C:/Users/蘇冠綸/OneDrive/桌面/niryohtml/weights/hub/BCVLMbQtBNK5uAjtQVWD/best.pt")



# --- 放置位置設定 ---
positions = positions_6axis if mode == "6軸" else positions_4axis
loading_root.destroy()

def update_progress_file(status, object_placement, positions, mode):
    progress = {
        "status": status,
        "mode": mode,
        "object_progress": {},
        "total_per_object": {}
    }
    for name, count in object_placement.items():
        progress["object_progress"][name] = count
        progress["total_per_object"][name] = len(positions[name])
    
    with open("progress.json", "w") as f:
        json.dump(progress, f)
# --- 狀態追蹤 ---
object_placement = {name: 0 for name in positions}
object_fully_placed = set()
processing = False
last_detect_time = 0
detect_hold_time = 1
bbox_centers = []
current_label = None

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("❌ 攝影機畫面讀取失敗")
        break

    current_time = time.time()

    if not processing:
        results = model.predict(frame, conf=0.5)
        detected = False

        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label = model.names[int(box.cls[0])]
                conf = float(box.conf[0])

                if label in object_fully_placed:
                    continue

                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2

                bbox_centers.append((cx, cy))
                current_label = label
                detected = True

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{label} {conf:.2f}", (cx, cy),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

                if last_detect_time == 0:
                    last_detect_time = current_time
                elif current_time - last_detect_time >= detect_hold_time:
                    processing = True
                break
            if detected:
                break

        if not detected:
            last_detect_time = 0
            bbox_centers.clear()
            current_label = None

    if processing:
        try:
            if bbox_centers and current_label:
                cx, cy = bbox_centers[-1]
                world_x = cx / 1280
                world_y = cy / 720

                robot.open_gripper(250)
                robot.move_joints([(-1.568), 0.61, (-0.578), 0.014, (-0.764), (-0.06)])
                robot.move_joints([(-1.567), (-0.59), (-0.634), (-0.069), (-0.377), 0.023])
                robot.close_gripper(250)
                robot.move_joints([(-1.52), 0.345, (-0.526), (-0.005), (-0.463), 0.089])

                if current_label not in object_placement:
                    object_placement[current_label] = 0

                placed_count = object_placement[current_label]

                if placed_count < len(positions[current_label]):
                    robot.move_joints(positions[current_label][placed_count])
                    robot.open_gripper(250)

                    object_placement[current_label] += 1
                    if object_placement[current_label] >= len(positions[current_label]):
                        object_fully_placed.add(current_label)


                    # 範例：夾完 engine 後傳送位置資訊
                        part_data = {
                                      "name": "engine",
                                       "x": 120,
                                       "y": 250
                                                              }
                    
                    requests.post(f"http://localhost:8000/add-object/{current_label}")

                robot.move_joints([(0), (0), (0), (0), (0), (0)])
        except Exception as e:
            print("❌ 控制錯誤:", e)

        last_detect_time = 0
        bbox_centers.clear()
        processing = False

    # --- 顯示目前模式與進度 ---  # <-- 修改點
    cv2.putText(frame, f"mode: {mode}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (50, 255, 255), 2)
    y_offset = 70
    for name, count in object_placement.items():
        text = f"{name}: {count}/{len(positions[name])}"
        cv2.putText(frame, text, (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 255), 2)
        y_offset += 30



    cv2.imshow("YOLO 零件辨識", frame)


    if cv2.waitKey(1) & 0xFF == ord('q'):
       if mode == '4axis':
        mode_img = cv2.imread('4axis.png')
    elif mode == '6axis':
        mode_img = cv2.imread('6axis.png')
    else:
        mode_img = None

    if mode_img is not None:
        cv2.imshow("Mode Image", mode_img)
        print(f"顯示模式圖片：{mode}.png")
        cv2.waitKey(0)  # 等使用者按任意鍵關閉圖片


cap.release()
cv2.destroyAllWindows()
robot.close_connection()
print("✅ 關閉程式")


