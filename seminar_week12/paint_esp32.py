import time
import tkinter as tk
from tkinter import ttk, colorchooser
import serial
from serial.tools import list_ports

W = H = 240
S = 2


class App:
    def __init__(self, root):
        self.root = root
        self.ser = None
        self.color = "#000000"
        self.last = None

        root.title("ESP32 Paint")
        bar = tk.Frame(root)
        bar.pack(fill="x")

        self.port = ttk.Combobox(bar, values=[p.device for p in list_ports.comports()], width=25)
        self.port.pack(side="left", padx=4, pady=4)
        tk.Button(bar, text="Conectare", command=self.connect).pack(side="left")
        tk.Button(bar, text="Culoare", command=self.pick).pack(side="left", padx=4)
        self.size = tk.Scale(bar, from_=1, to=10, orient="horizontal")
        self.size.set(3)
        self.size.pack(side="left")
        tk.Button(bar, text="Sterge", command=self.clear).pack(side="left", padx=4)
        self.status = tk.Label(bar, text="Neconectat", fg="red")
        self.status.pack(side="left", padx=4)

        self.canvas = tk.Canvas(root, width=W * S, height=H * S, bg="white")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.move)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def connect(self):
        if self.ser:
            self.ser.close()
        try:
            self.ser = serial.Serial(self.port.get(), 115200)
            time.sleep(2)
            self.status.config(text="Conectat", fg="green")
            self.clear()
        except serial.SerialException:
            self.ser = None
            self.status.config(text="Eroare port", fg="red")

    def pick(self):
        color = colorchooser.askcolor(self.color)[1]
        if color:
            self.color = color

    def rgb565(self):
        r, g, b = (int(self.color[i:i + 2], 16) for i in (1, 3, 5))
        return (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3

    def send(self, msg):
        if self.ser:
            self.ser.write((msg + "\n").encode())

    def dot(self, x, y):
        r = self.size.get()
        self.canvas.create_oval((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S,
                                fill=self.color, outline=self.color)
        self.send(f"P {x} {y} {r} {self.rgb565()}")

    def press(self, e):
        self.last = (e.x // S, e.y // S)
        self.dot(*self.last)

    def move(self, e):
        if not self.last:
            return
        x0, y0 = self.last
        x1, y1 = e.x // S, e.y // S
        n = max(abs(x1 - x0), abs(y1 - y0)) // max(self.size.get() // 2, 1) + 1
        for i in range(1, n + 1):
            self.dot(x0 + (x1 - x0) * i // n, y0 + (y1 - y0) * i // n)
        self.last = (x1, y1)

    def release(self, e):
        self.last = None

    def clear(self):
        self.canvas.delete("all")
        self.send("C")

    def close(self):
        if self.ser:
            self.ser.close()
        self.root.destroy()


root = tk.Tk()
App(root)
root.mainloop()
