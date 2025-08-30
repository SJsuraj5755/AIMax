import keyboard

print("Press F6 to test...")

while True:
    if keyboard.is_pressed("F6"):
        print("F6 was pressed!")
        break

