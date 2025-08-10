import tkinter as tk
import random
from PIL import Image, ImageTk  # 新增
import os
import sys

W, H = 64, 36
CELL_SIZE = 20

class SnakeGame:
    def __init__(self, master):
        self.master = master
        self.canvas = tk.Canvas(master, width=W*CELL_SIZE, height=H*CELL_SIZE, bg="white")
        self.canvas.pack()
        self.snake = [(W // 2, H // 2)]
        self.dx, self.dy = 1, 0
        self.apples = []
        self.apples.append(self.random_apple())
        self.running = True
        self.speed = 200
        self.master.bind("<Key>", self.on_key)
        self.master.bind("<KeyRelease>", self.on_key_release)
        # 获取资源路径
        if getattr(sys, 'frozen', False):
            # 打包后
            base_path = sys._MEIPASS
        else:
            # 源码运行
            base_path = os.path.dirname(os.path.abspath(__file__))
        img_path = lambda name: os.path.join(base_path, "IMG", name)
        pil_img = Image.open(img_path("apple.png")).resize((28, 28), Image.LANCZOS)
        self.apple_img = ImageTk.PhotoImage(pil_img)
        # 加载四个方向的蛇头图片并缩放为20x20
        self.snake_head_imgs = {
            "L": ImageTk.PhotoImage(Image.open(img_path("Snake Head L.png")).resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            "R": ImageTk.PhotoImage(Image.open(img_path("Snake Head R.png")).resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            "U": ImageTk.PhotoImage(Image.open(img_path("Snake Head U.png")).resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
            "D": ImageTk.PhotoImage(Image.open(img_path("Snake Head D.png")).resize((CELL_SIZE, CELL_SIZE), Image.LANCZOS)),
        }
        self.update()
        self.master.after(5000, self.generate_apple)

    def random_apple(self):
        while True:
            pos = (random.randint(0, W-1), random.randint(0, H-1))
            if pos not in self.snake and pos not in self.apples:
                return pos

    def generate_apple(self):
        if len(self.apples) < 6:
            self.apples.append(self.random_apple())
        self.master.after(5000, self.generate_apple)

    def on_key(self, event):
        key = event.keysym.lower()
        if key in ("w", "up") and not (self.dx == 0 and self.dy == 1):
            self.dx, self.dy = 0, -1
        elif key in ("s", "down") and not (self.dx == 0 and self.dy == -1):
            self.dx, self.dy = 0, 1
        elif key in ("a", "left") and not (self.dx == 1 and self.dy == 0):
            self.dx, self.dy = -1, 0
        elif key in ("d", "right") and not (self.dx == -1 and self.dy == 0):
            self.dx, self.dy = 1, 0
        elif key == "m":
            self.speed = 80  # 加速

    def on_key_release(self, event):
        key = event.keysym.lower()
        if key == "m":
            self.speed = 200  # 恢复正常速度

    def move(self):
        x, y = self.snake[0]
        nx = x + self.dx
        ny = y + self.dy
        # 判断是否撞墙
        if nx < 0 or nx >= W or ny < 0 or ny >= H or (nx, ny) in self.snake:
            self.running = False
            self.canvas.create_text(W*CELL_SIZE//2, H*CELL_SIZE//2, text="Game Over!", fill="red", font=("Arial", 32))
            return
        self.snake.insert(0, (nx, ny))
        if (nx, ny) in self.apples:
            self.apples.remove((nx, ny))
        else:
            self.snake.pop()

    def draw(self):
        self.canvas.delete("all")
        # 判断蛇头方向
        direction = "R"
        if self.dx == -1 and self.dy == 0:
            direction = "L"
        elif self.dx == 1 and self.dy == 0:
            direction = "R"
        elif self.dx == 0 and self.dy == -1:
            direction = "U"
        elif self.dx == 0 and self.dy == 1:
            direction = "D"
        # 画蛇头（对应方向图片）
        if self.snake:
            x, y = self.snake[0]
            self.canvas.create_image(
                x*CELL_SIZE + CELL_SIZE//2,
                y*CELL_SIZE + CELL_SIZE//2,
                image=self.snake_head_imgs[direction]
            )
        # 画蛇身体（方块，颜色rgb(31, 197, 65)，白色边框）
        for x, y in self.snake[1:]:
            self.canvas.create_rectangle(
                x*CELL_SIZE, y*CELL_SIZE,
                (x+1)*CELL_SIZE, (y+1)*CELL_SIZE,
                fill="#1fc541",
                outline="white",
                width=2
            )
        # 画所有苹果（用图片，居中显示）
        for ax, ay in self.apples:
            self.canvas.create_image(
                ax*CELL_SIZE + CELL_SIZE//2,
                ay*CELL_SIZE + CELL_SIZE//2,
                image=self.apple_img
            )

    def update(self):
        if self.running:
            self.move()
            self.draw()
            self.master.after(self.speed, self.update)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("贪吃蛇")
    SnakeGame(root)
    root.mainloop()