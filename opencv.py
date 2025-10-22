import cv2
from ultralytics import YOLO
import numpy as np

# 載入 YOLO 模型
model = YOLO("https://hub.ultralytics.com/models/BCVLMbQtBNK5uAjtQVWD")  # 請確認這裡的模型名稱與你的模型相符

# 初始化攝影機
cap = cv2.VideoCapture(1)  # 0 代表內建攝影機，若用 USB 攝影機則換成 1

# 設定解析度為 720p
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

def get_distance_to_center(x1, y1, x2, y2, frame_center):
    """計算物件的中心點與畫面中心的歐式距離"""
    object_center_x = (x1 + x2) // 2
    object_center_y = (y1 + y2) // 2
    return np.linalg.norm(np.array([object_center_x, object_center_y]) - np.array(frame_center))

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("攝影機畫面讀取失敗")
        break

    frame = cv2.resize(frame, (1280, 720))  # 設定為 720p 解析度
    h, w, _ = frame.shape
    frame_center = (w // 2, h // 2)  # 畫面的中心點

    # 執行 YOLO 物件偵測
    results = model.predict(frame)

    closest_objects = []

    for result in results:
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])  # 取得置信度
                cls = int(box.cls[0])  # 取得物件類別
                label = model.names.get(cls, f"Obj {cls}")

                # 計算物體中心點與畫面中心的距離
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                distance = get_distance_to_center(x1, y1, x2, y2, frame_center)

                # 記錄該物體
                closest_objects.append((distance, x1, y1, x2, y2, label, conf))

    # 按距離排序
    closest_objects.sort(key=lambda obj: obj[0])

    # 取前 3 個最接近畫面中心的物體
    for obj in closest_objects[:3]:  
        _, x1, y1, x2, y2, label, conf = obj

        # 計算新縮小的邊界框
        new_w = int((x2 - x1) * 0.6)  # 讓框變小一些
        new_h = int((y2 - y1) * 0.6)
        new_x1 = x1 + (x2 - x1 - new_w) // 2
        new_y1 = y1 + (y2 - y1 - new_h) // 2
        new_x2 = new_x1 + new_w
        new_y2 = new_y1 + new_h

        # 畫出新的縮小框
        cv2.rectangle(frame, (new_x1, new_y1), (new_x2, new_y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} {conf:.2f}", (new_x1, new_y1 - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # 顯示影像
    cv2.imshow("YOLO Detection", frame)

    # 按 'q' 離開
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()



