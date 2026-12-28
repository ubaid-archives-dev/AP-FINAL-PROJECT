import tkinter as tk

root = tk.Tk()
root.title("Campus desk")
root.geometry("420x220+80+60")
root.configure(background="#edf4ef")
root.resizable(True, False)

status = tk.StringVar(root, value="Desk is open.")


def open_details():
    child = tk.Toplevel(root)
    child.title("Desk details")
    child.transient(root)
    tk.Label(child, text="Office hours: 09:00-16:00", padx=18, pady=12).pack()
    tk.Button(child, text="Close", command=child.destroy).pack(pady=8)


def close_app():
    root.destroy()


tk.Label(
    root,
    textvariable=status,
    bg="#edf4ef",
    font="TkHeadingFont",
).pack(pady=14)
tk.Button(root, text="Office hours", command=open_details).pack()
tk.Button(root, text="Exit", command=close_app).pack(pady=8)

root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()