import tkinter as tk
from tkinter import ttk
root = tk.Tk()
root.title("LIBRARY LOAN APP")
root.geometry("400x260+80+60")
root.configure(bg="#edf4ef")
root.resizable(True, False)

badge = tk.PhotoImage(master=root, width=16, height=16)
badge.put(("red" ), to=(0, 0, 16, 16))
header = ttk.Label(root, text="Library Loan Desk", image=badge, compound="left")
header.image = badge
header.pack(anchor="w", padx=12, pady=(10, 6))

form = ttk.LabelFrame(root, text="Loan Request", padding=12)
form.pack(fill="x", padx=12)

copy_id =tk.StringVar(root)
member_id = tk.StringVar(root)
status = tk.StringVar(root , value="RReady")

ttk.Label(form, text="Copy ID").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 6))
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
root.mainloop()