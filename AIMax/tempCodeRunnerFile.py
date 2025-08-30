import torch
import pyautogui
import numpy as np
import cv2
import time

# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')

# Set screen resolution (adjust to your screen)
screen_width, screen_height = pyautogui.size()
center_x, center_y = screen_width // 2, screen_height // 2

# Main loop
while True:
    screenshot = pyautogui.screenshot()
    frame = np.array(screenshot)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    # YOLO detects
    results = model(frame)
    detections = results.pandas().xyxy[0]

    for _, row in detections.iterrows():
        label = row['name']
        if label == 'person':  # Simplified: assumes 'enemy' is a person
            x_center = int((row['xmin'] + row['xmax']) / 2)
            y_center = int((row['ymin'] + row['ymax']) / 2)

            # Move mouse towards detected enemy
            move_x = x_center - center_x
            move_y = y_center - center_y
            pyautogui.moveRel(move_x / 10, move_y / 10, duration=0.05)
            break  # Lock on to one target

    time.sleep(0.1)
