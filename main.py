from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import subprocess
import threading
import time
import json
import os
import random

app = FastAPI()
class ModeRequest(BaseModel):
    mode: str
# 靜態資源與模板路徑設定
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 預設主頁面
@app.get("/", response_class=HTMLResponse)
def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 執行外部 Python 腳本
@app.get("/run-script")
def run_script(mode: str = "4軸"):
    progress["mode"] = mode  # 同步更新模式
    result = subprocess.run(["python", "test.py", mode], capture_output=True, text=True, encoding="utf-8")

    return {"output": result.stdout + result.stderr}

# 零件與擺放位置數量設定
positions = {
    "Propeller": [1, 2, 3, 4],
    "Engine": [1, 2, 3, 4],
    "esc": [1, 2, 3, 4],
    "frame": [1, 2, 3, 4],
    "frame1": [1, 2]
}

# 夾取進度記錄
progress = {
    "status": "尚未開始",
    "mode": "4軸",
    "object_progress": {name: 0 for name in positions},
    "total_per_object": {name: len(pos) for name, pos in positions.items()}
}

# 查詢目前夾取進度
@app.get("/get-progress")
def get_progress():
    if os.path.exists("progress.json"):
        with open("progress.json", "r") as f:
            data = json.load(f)
        return JSONResponse(content=data)
    else:
        return JSONResponse(content=progress)

# 啟動夾取流程（模擬）
@app.post("/start-operation")
def start_operation(mode: str = "4軸"):
    progress["mode"] = mode
    progress["status"] = "進行中"
    progress["object_progress"] = {name: 0 for name in positions}

    def run():
        for i in range(max(progress["total_per_object"].values())):
            for name in progress["object_progress"]:
                if progress["object_progress"][name] < progress["total_per_object"][name]:
                    time.sleep(1.5)  # 模擬夾取耗時
                    progress["object_progress"][name] += 1
        progress["status"] = "✅ 完成"
       
        
        # 可選儲存為檔案
        # 在寫入 JSON 時指定 UTF-8 編碼
        with open("progress.json", "w", encoding="utf-8") as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)


    threading.Thread(target=run).start()
    return {"message": "開始夾取流程"}
    
# 被夾取的物件列表
picked_objects = []

@app.get("/get-placed-objects")
def get_placed_objects():
    return JSONResponse(content={"placed": picked_objects})

@app.post("/add-object/{object_type}")
def add_object(object_type: str):
    picked_objects.append(object_type)
    return {"message": f"{object_type} 已加入"}

# 機械手臂位置模型
class ArmPosition(BaseModel):
    x: float
    y: float
    part: str

# 回傳目前機械手臂位置與夾取的零件（根據模式）
@app.get("/get-arm-position", response_model=ArmPosition)
async def get_arm_position():
    part = random.choice(list(positions.keys()))

    if progress["mode"] == "6軸":
        x = random.uniform(0, 1000)
        y = random.uniform(0, 800)
    else:  # 預設為 4軸
        x = random.uniform(0, 600)
        y = random.uniform(0, 400)

    return ArmPosition(x=x, y=y, part=part)

@app.post("/complete-parts")
async def complete_parts(mode: str):
    # 這裡假設模式已經確定是 4 軸或 6 軸
    return {"mode": mode}

@app.get("/get-mode-result")
async def get_mode_result():
    try:
        with open("static/mode_result.txt", "r") as f:
            mode = f.read().strip()
        return {"mode": mode}
    except FileNotFoundError:
        return JSONResponse(content={"mode": "none"}, status_code=404)
    
current_mode = "4axis"  # 你在切換模式時也要更新這個變數

@app.get("/get-mode-image")
def get_mode_image():
    return JSONResponse(content={"mode": current_mode})


# 你的程式（跟剛剛貼的一模一樣）
# ...

# 最後這裡加上
#if __name__ == "__main__":
   # import uvicorn
   # uvicorn.run("main:app", host="192.168.92.72", port=8000, reload=True)
