"""Russian GUI for experimental Theme Studio. Run as the desktop user."""
import queue
import subprocess
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from engine import PROFILES

root = tk.Tk()
root.title("Linux Fox Sage • Theme Studio 0.19.0 Alpha")
root.geometry("720x500")
root.minsize(520, 380)
frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)
ttk.Label(frame, text="Mac Edition — Real Appearance", font=("Sans", 18, "bold")).pack(anchor="w")
ttk.Label(frame, text="Оригинальные стили Plasma 6 и цветовые схемы.\nDock, виджеты, иконки и оформление окон ещё не интегрированы.", wraplength=600).pack(anchor="w", pady=8)
titles = {p["title"]: key for key,p in PROFILES.items()}
choice = ttk.Combobox(frame, values=list(titles), state="readonly")
choice.current(0)
choice.pack(fill="x", pady=8)
bar = ttk.Frame(frame)
bar.pack(fill="x", pady=8)
log = tk.Text(frame, height=12, wrap="word")
log.pack(fill="both", expand=True)
events = queue.Queue()
busy = False

def worker(args):
    try:
        process = subprocess.Popen([sys.executable, "-u", str(Path(__file__).with_name("engine.py")), *args],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            events.put(("text", line))
        events.put(("done", process.wait()))
    except Exception as exc:
        events.put(("text", str(exc)))
        events.put(("done", 1))

def start(args):
    global busy
    if busy:
        return
    busy = True
    for button in buttons:
        button.configure(state="disabled")
    log.delete("1.0", "end")
    threading.Thread(target=worker, args=(args,), daemon=True).start()

def install():
    if messagebox.askyesno("Установка", "Скачать и применить оригинальный стиль и цвета? Перед установкой будет сохранена резервная копия."):
        start(["install", titles[choice.get()]])

def restore():
    if messagebox.askyesno("Восстановление", "Вернуть сохранённые настройки? Изменения kdeglobals и plasmarc после установки будут потеряны. После восстановления потребуется повторный вход в KDE."):
        start(["restore"])

buttons = [ttk.Button(bar, text="Проверить систему", command=lambda:start(["doctor"])),
           ttk.Button(bar, text="Установить тему", command=install),
           ttk.Button(bar, text="Восстановить", command=restore)]
for button in buttons:
    button.pack(side="left", padx=4)

def poll():
    global busy
    try:
        while True:
            kind, value = events.get_nowait()
            if kind == "text":
                log.insert("end", value)
                log.see("end")
            else:
                busy = False
                log.insert("end", "\nКод завершения: " + str(value) + "\n")
                for button in buttons:
                    button.configure(state="normal")
    except queue.Empty:
        pass
    root.after(100, poll)

def close():
    if busy:
        messagebox.showwarning("Theme Studio", "Дождитесь завершения текущей операции.")
    else:
        root.destroy()

root.protocol("WM_DELETE_WINDOW", close)
root.after(100, poll)
root.mainloop()
