# desktop_effects_v7_0.py
import win32gui, win32con, win32api, random, time, threading, msvcrt, sys, ctypes
from playsound import playsound
import time

STAGES = 201
STOP_POLL_INTERVAL = 0.01

# === Utils ===
def get_desktop_dc():
    hwnd = win32gui.GetDesktopWindow()
    return win32gui.GetDC(hwnd)

def random_color():
    return win32api.RGB(random.randint(0,255),
                        random.randint(0,255),
                        random.randint(0,255))

def darker_color(color, factor=0.6):
    r = int(color & 0xFF)
    g = int((color >> 8) & 0xFF)
    b = int((color >> 16) & 0xFF)
    return win32api.RGB(int(r*factor), int(g*factor), int(b*factor))

# === Effects ===
def rainbow_stage(hdc, w, h, stop_event=None):
    bar_height = 40
    for loop in range(200):
        if stop_event and stop_event.is_set(): return
        for y in range(0, h, bar_height):
            brush = win32gui.CreateSolidBrush(random_color())
            win32gui.FillRect(hdc,(0,y,w,y+bar_height),brush)
            win32gui.DeleteObject(brush)
        time.sleep(0.05)

def flashing_lights(hdc, w, h, stop_event=None):
    for _ in range(120):
        if stop_event and stop_event.is_set(): return
        brush = win32gui.CreateSolidBrush(random_color())
        win32gui.FillRect(hdc,(0,0,w,h),brush)
        win32gui.DeleteObject(brush)
        time.sleep(0.05)

def shaking_desktop(hdc, w, h, stop_event=None):
    for _ in range(80):
        if stop_event and stop_event.is_set(): return
        dx, dy = random.randint(-30,30), random.randint(-30,30)
        try:
            win32gui.BitBlt(hdc, dx, dy, w-abs(dx), h-abs(dy), hdc, 0, 0, win32con.SRCCOPY)
        except: pass
        time.sleep(0.02)

def moving_3d_squares(hdc, w, h, stop_event=None):
    squares = []
    for _ in range(15):
        squares.append({
            "x": random.randint(0,w-160),
            "y": random.randint(0,h-160),
            "dx": random.choice([-12,-10,10,12]),
            "dy": random.choice([-12,-10,10,12]),
            "size": random.randint(80,160),
            "color": random_color()
        })

    for loop in range(400):
        if stop_event and stop_event.is_set(): return
        for sq in squares:
            sq["x"] += sq["dx"]
            sq["y"] += sq["dy"]
            if sq["x"] < 0 or sq["x"]+sq["size"] > w: sq["dx"] *= -1
            if sq["y"] < 0 or sq["y"]+sq["size"] > h: sq["dy"] *= -1

            brush = win32gui.CreateSolidBrush(sq["color"])
            win32gui.FillRect(hdc,(sq["x"],sq["y"],sq["x"]+sq["size"],sq["y"]+sq["size"]),brush)
            win32gui.DeleteObject(brush)

            shadow_color = darker_color(sq["color"])
            sbrush = win32gui.CreateSolidBrush(shadow_color)
            offset = sq["size"]//5
            win32gui.FillRect(hdc,(sq["x"]+offset,sq["y"]+offset,
                                   sq["x"]+sq["size"]+offset,
                                   sq["y"]+sq["size"]+offset),sbrush)
            win32gui.DeleteObject(sbrush)
        time.sleep(0.02)

def desktop_fly_off(hdc,w,h,stop_event=None):
    for repeat in range(30):
        if stop_event and stop_event.is_set(): return
        for shift in range(0, w, 50):
            try: win32gui.BitBlt(hdc, shift, 0, w-shift, h, hdc, 0, 0, win32con.SRCCOPY)
            except: pass
            time.sleep(0.01)
        for shift in range(0, h, 50):
            try: win32gui.BitBlt(hdc, 0, shift, w, h-shift, hdc, 0, 0, win32con.SRCCOPY)
            except: pass
            time.sleep(0.01)

# === Stage Runner ===
def run_stage(stage,hdc,w,h,stop_event):
    effects = [rainbow_stage, flashing_lights, shaking_desktop, moving_3d_squares, desktop_fly_off]
    effect = random.choice(effects)
    effect(hdc,w,h,stop_event)

# === Boss Key ===
def boss_key_monitor(stop_event):
    try:
        while not stop_event.is_set():
            if msvcrt.kbhit() and msvcrt.getwch().lower()=='b':
                stop_event.set()
                return
            time.sleep(STOP_POLL_INTERVAL)
    except:
        stop_event.set()

# === Warnings ===
def show_warnings():
    style = 0x30
    res1 = ctypes.windll.user32.MessageBoxW(0,
        "⚠ You have opened Let's Die Computer.\n\n"
        "This will run rainbow, 3D squares, desktop shake, fly-off, and sound.\n\nAre you sure?",
        "Warning", style | 0x1)
    if res1 != 1: sys.exit(0)
    res2 = ctypes.windll.user32.MessageBoxW(0,
        "⚠ Are you REALLY sure you want to run this?",
        "Final Warning", style | 0x1)
    if res2 != 1: sys.exit(0)

# === Main ===
def main():
    show_warnings()

    # ✅ Start the sound AFTER the second warning
    threading.Thread(target=lambda: playsound("salinewin-made-with-Voicemod.mp3"), daemon=True).start()
    times = 3
    time.sleep(0.2)  # Optional pause

    print("🌈 Desktop Effects v7.0 – Rainbow + Shake + Flash + 3D Squares + Fly-off + MP3 Sound 🌈")
    stop_event = threading.Event()
    hdc = get_desktop_dc()
    w,h = win32api.GetSystemMetrics(0), win32api.GetSystemMetrics(1)

    threading.Thread(target=boss_key_monitor,args=(stop_event,),daemon=True).start()

    try:
        for stage in range(1, STAGES+1):
            if stop_event.is_set(): break
            print(f"▶ Running stage {stage}/{STAGES}")
            run_stage(stage, hdc, w, h, stop_event)
    except KeyboardInterrupt:
        stop_event.set()
    finally:
        stop_event.set()
        try: win32gui.ReleaseDC(win32gui.GetDesktopWindow(),hdc)
        except: pass
        print("✅ Desktop restored. Effects and sound stopped.")

if __name__=="__main__":
    main()