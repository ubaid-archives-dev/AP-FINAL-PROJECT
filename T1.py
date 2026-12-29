import csv
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import ttk

EXPORT_PATH= Path("loans_export.csv")
root = tk.Tk()
root.title("LIBRARY LOAN APP")
root.geometry("400x260+80+60")
root.configure(bg="#edf4ef")
root.resizable(True, True)
root.minsize(780, 520)

badge = tk.PhotoImage(master=root, width=16, height=16)
badge.put(("red" ), to=(0, 0, 16, 16))

top_bar =ttk.Frame(root, padding=(12, 10, 12, 6))
top_bar.pack(fill="x")

header = ttk.Label(root, text="Library Loan Desk", image=badge, compound="left")
header.image = badge
header.pack(side="left")

nav_bar =ttk.Frame(top_bar)
nav_bar.pack(side="left")

form = ttk.LabelFrame(root, text="Loan Request", padding=12)
form.pack(fill="x", padx=12)

copy_id =tk.StringVar(root)
member_id = tk.StringVar(root)
status = tk.StringVar(root , value="RReady")


ttk.Label(form, text="Copy ID").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 6))
copy_entry = ttk.Entry(form, textvariable=copy_id)
copy_entry.grid(row=0, column=1, sticky="ew", pady=3)
ttk.Label(form, text="Member ID").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
member_entry = ttk.Entry(form, textvariable=member_id)
member_entry.grid(row=1, column=1, sticky="ew", pady=3)
form.columnconfigure(1, weight=1)
ttk.Label(root, textvariable=status).pack(anchor='w', padx=12, pady=8)
def open_rules():
  child = tk.Toplevel(root)
  child.title("LOAN RULES")
  child.geometry("400x260+80+60")
  child.transient(root)
  box = ttk.LabelFrame(child, text="DESK RULES", padding=12)
  box.pack(fill="both", expand=True, padx=12)
  rules=("1. Maximum one active loan per copy.\n"
        "2. Verify both Copy ID and Member ID before check-out.\n"
        "3. Confirm the due date on the receipt before closing.")
  tk.Message(box, text=rules, width=360,).pack(padx=12, pady=12)
  ttk.Button(box, text='Close', command=child.destroy).pack(pady=(12,10))
  child.protocol("WM_DELETE_WINDOW", child.destroy)

ttk.Button(root, text="LOAN RULES", command=open_rules).pack(anchor="w", padx=12, pady=(6, 0))
root.protocol("WM_DELETE_WINDOW", root.destroy)

def check_out():
    c=copy_id.get().strip()
    m=member_id.get().strip()
    if not c or not m:
       status.set("Enter both IDS")
    copy_id.set(c)
    member_id.set(m)
    copy_entry.configure(state="readonly")
    member_entry.configure(state="readonly")
    checkout_button.state(["disabled"])
    status.set(f"staged: {c}--{m}")

def clear_form():
   copy_entry.configure(state="normal")
   member_entry.configure(state="normal")
   checkout_button.state(["disabled"])
   copy_id.set("")
   member_id.set("")
   status.set("ready  .")
button = ttk.Frame(root)
button.pack(fill="x", padx=12)

checkout_button = ttk.Button(button, text="Check out", command=check_out)
checkout_button.pack(side="left", padx=(0, 6))
ttk.Button(button, text="Clear", command=clear_form).pack(side="left", padx=(0, 6))
ttk.Button(button, text="Rules", command=open_rules).pack(side="right")

root.protocol("WM_DELETE_WINDOW", root.destroy)
root.mainloop()