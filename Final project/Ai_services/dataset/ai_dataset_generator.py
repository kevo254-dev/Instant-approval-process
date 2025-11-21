"""
Synthetic floorplan generator for quick prototyping.

Generates:
 - images/ (PNG)
 - labels/ (YOLO .txt) with format: <class> <x_center> <y_center> <w> <h> (normalized 0..1)

Classes (example):
0 = wall_rect (room)
1 = door (circle)
2 = window (small rect)
3 = title_block

This is synthetic and intentionally simplistic. Use it to test YOLO training pipelines quickly.
"""

import os, random, math
from PIL import Image, ImageDraw, ImageFont

OUT = "synthetic_dataset"
IMG_DIR = os.path.join(OUT, "images")
LBL_DIR = os.path.join(OUT, "labels")
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(LBL_DIR, exist_ok=True)

IMG_W = 1024
IMG_H = 1024

def write_yolo_label(filename, objects):
    # objects: list of (class_id, x_center, y_center, w, h) in pixels
    with open(filename, "w") as f:
        for cls, xc, yc, w, h in objects:
            f.write(f"{cls} {xc/IMG_W:.6f} {yc/IMG_H:.6f} {w/IMG_W:.6f} {h/IMG_H:.6f}\\n")

def random_room(draw, margin=40):
    x1 = random.randint(margin, IMG_W//2)
    y1 = random.randint(margin, IMG_H//2)
    x2 = random.randint(IMG_W//2, IMG_W - margin)
    y2 = random.randint(IMG_H//2, IMG_H - margin)
    draw.rectangle([x1,y1,x2,y2], outline="black", width=6)
    return (x1,y1,x2,y2)

def add_door(draw, room):
    x1,y1,x2,y2 = room
    # door on random wall
    side = random.choice(["top","bottom","left","right"])
    if side == "top":
        dx = random.randint(x1+20,x2-20)
        dy = y1
        draw.arc([dx-12,dy-12,dx+12,dy+12], start=0, end=180, fill="black", width=3)
        return (1, dx, dy, 24, 24)
    if side == "bottom":
        dx = random.randint(x1+20,x2-20)
        dy = y2
        draw.arc([dx-12,dy-12,dx+12,dy+12], start=180, end=360, fill="black", width=3)
        return (1, dx, dy, 24, 24)
    if side == "left":
        dx = x1
        dy = random.randint(y1+20,y2-20)
        draw.arc([dx-12,dy-12,dx+12,dy+12], start=90, end=270, fill="black", width=3)
        return (1, dx, dy, 24, 24)
    dx = x2
    dy = random.randint(y1+20,y2-20)
    draw.arc([dx-12,dy-12,dx+12,dy+12], start=270, end=90, fill="black", width=3)
    return (1, dx, dy, 24, 24)

def add_window(draw, room):
    x1,y1,x2,y2 = room
    wx = random.randint(x1+20,x2-20)
    wy = random.randint(y1+20,y2-20)
    w = 40
    h = 12
    draw.rectangle([wx-w//2,wy-h//2, wx+w//2, wy+h//2], outline="blue", width=3)
    return (2, wx, wy, w, h)

def add_title_block(draw):
    # bottom-right corner small rectangle with text
    w = 300; h = 120
    x2 = IMG_W - 20; y2 = IMG_H - 20
    x1 = x2 - w; y1 = y2 - h
    draw.rectangle([x1,y1,x2,y2], outline="black", width=2)
    try:
        font = ImageFont.load_default()
        draw.text((x1+8,y1+8), "Title: Synthetic Plan\\nScale: 1:100", fill="black", font=font)
    except:
        pass
    xc = (x1+x2)//2; yc = (y1+y2)//2
    return (3, xc, yc, w, h)

def generate_one(idx):
    img = Image.new("RGB", (IMG_W, IMG_H), "white")
    draw = ImageDraw.Draw(img)
    objects = []
    # draw multiple rooms
    n_rooms = random.randint(2,5)
    rooms = []
    for _ in range(n_rooms):
        r = random_room(draw)
        rooms.append(r)
        x1,y1,x2,y2 = r
        xc = (x1+x2)//2; yc = (y1+y2)//2; w = x2-x1; h = y2-y1
        objects.append((0, xc, yc, w, h))
        # add a door
        objects.append(add_door(draw, r))
        # add a window sometimes
        if random.random() < 0.7:
            objects.append(add_window(draw, r))
    # title block
    objects.append(add_title_block(draw))
    img_path = os.path.join(IMG_DIR, f"plan_{idx:04d}.png")
    lbl_path = os.path.join(LBL_DIR, f"plan_{idx:04d}.txt")
    img.save(img_path)
    write_yolo_label(lbl_path, objects)
    print("Generated", img_path)

def generate_dataset(n=100):
    for i in range(n):
        generate_one(i+1)

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=100, help="number of images")
    args = p.parse_args()
    generate_dataset(args.n)
