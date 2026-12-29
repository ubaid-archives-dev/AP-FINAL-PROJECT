from datetime import date
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("LIBRARY LOAN APP")
root.geometry("860x540")
root.configure(bg="#edf4ef")
root.resizable(True, True)

loans =[] # loan ki aik kahli list
next_seq =1 # sequence id 1 2 3 .........

badge = tk.PhotoImage(master=root, width=16, height=16)
badge.put(("red" ), to=(0, 0, 16, 16))

#sab sa upar kia top bar samjha kia

top_bar =ttk.Frame(root, padding=(12, 10, 12, 6))
top_bar.pack(fill="x")

header = ttk.Label(top_bar, text="Library Loan Desk", image=badge, compound="left")
header.image = badge
header.pack(side="left")

nav_bar =ttk.Frame(top_bar)
nav_bar.pack(side="right")

desk_screen =ttk.Frame(root, padding=(12, 0, 12, 8))
report_screen =ttk.Frame(root, padding=12)
chart_screen = ttk.Frame(root, padding=12)
export_screen = ttk.Frame(root, padding=12)
screens ={"desk": desk_screen, "report": report_screen, "chart": chart_screen, "export": export_screen}

report_box =tk.Text(report_screen, state="disabled")
report_box.pack(fill="both",expand=True)
ttk.Button(report_screen, text="BACK TO DESK", command=lambda: show_screen("desk")).pack(anchor="w" ,pady=6)

ttk.Label(chart_screen, text="Chart view (T6 mein add hoga).").pack(anchor="w", pady=(0, 8))
ttk.Button(chart_screen, text="Back to Desk", command=lambda: show_screen("desk")).pack(anchor="w")

ttk.Label(export_screen, text="Export view (T6 mein add hoga).").pack(anchor="w", pady=(0, 8))
ttk.Button(export_screen, text="Back to Desk", command=lambda: show_screen("desk")).pack(anchor="w")

def refresh_report():
    lines = [f"{r['id']} | {r['copy']} | {r['member']} | {r['subject']} | {r['status']}" for r in loans]
    report_box.configure(state="normal")
    report_box.delete("1.0", "end")
    report_box.insert("1.0", "\n".join(lines))
    report_box.configure(state="disabled")


def show_screen(name):
   for frame in screens.values():
      frame.pack_forget()
   screens[name].pack(fill="both", expand=True)
   if name == "report":
      refresh_report()


for label, key in [("Desk", "desk"), ("Report", "report"), ("Chart", "chart"), ("Export", "export")]:
    ttk.Button(nav_bar, text=label, command=lambda k=key: show_screen(k)).pack(side="left", padx=(0, 6))


form = ttk.LabelFrame(desk_screen, text="Loan Request", padding=12)
form.pack(fill="x", padx=12)

copy_var =tk.StringVar(root)
member_var = tk.StringVar(root)
status_var = tk.StringVar(root , value="Active")
subject_var= tk.StringVar(root)
loan_date_var = tk.StringVar(root, value=date.today().isoformat())
msg_var =tk.StringVar(value="Ready")

rows =[
   ("Copy ID", copy_var),
    ("Member ID", member_var),
    ("Subject", subject_var),
    ("Loan Date", loan_date_var),
]
for i, (label, var) in enumerate(rows):
   ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", padx=(0, 8), pady=3)
   ttk.Entry(form, textvariable=var).grid(row=i, column=1, sticky="ew", pady=3)

ttk.Label(form, text="Status").grid(row=4, column=0, sticky="w", padx=(0, 8), pady=3)
ttk.Combobox(
    form,
    textvariable=status_var,
    values=("Active", "Returned", "Overdue"),
    state="readonly",
).grid(row=4, column=1, sticky="ew", pady=3)
form.columnconfigure(1, weight=1)

actions = ttk.Frame(desk_screen, padding=(0, 8))
actions.pack(fill="x")
cols = ("id", "copy", "member", "subject", "date", "status")
tree = ttk.Treeview(desk_screen, columns=cols, show="headings", height=10)
for col, title in zip(cols, ("ID", "Copy ID", "Member ID", "Subject", "Date", "Status")):
    tree.heading(col, text=title)
    tree.column(col, width=120, anchor="w")
tree.pack(fill="both", expand=True)

def open_rules():
   win = tk.Toplevel(root)
   win.title("Loan Rules")
   win.transient(root)
   ttk.Label(win, text="1. One active loan per copy.\n2. Verify Copy ID and Member ID.", padding=16).pack()
   ttk.Button(win, text="Close", command=win.destroy).pack(pady=(0, 12))

def refresh_table():
   tree.delete(*tree.get_children())
   for r in loans:
      tree.insert("", "end", values=(r["id"], r["copy"], r["member"], r["subject"], r["date"], r["status"]))

def check_out():
   global next_seq
   copy_id = copy_var.get().strip()
   member_id = member_var.get().strip()
   if not copy_id or not member_id:
        msg_var.set("Enter both Copy ID and Member ID.")
        return
   loan = {
        "id": f"L-{next_seq:03d}",
        "copy": copy_id,
        "member": member_id,
        "subject": subject_var.get().strip() or "-",
        "date": loan_date_var.get().strip() or date.today().isoformat(),
        "status": status_var.get(),
   }
   next_seq += 1
   loans.append(loan)
   refresh_table()
   msg_var.set(f"Added {loan['id']}.")

def clear_form():
   copy_var.set("")
   member_var.set("")
   subject_var.set("")
   loan_date_var.set(date.today().isoformat())
   status_var.set("Active")
   msg_var.set("Ready.")

ttk.Button(actions, text="Check out", command=check_out).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Clear", command=clear_form).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Rules", command=open_rules).pack(side="right")

ttk.Label(root, textvariable=msg_var, padding=(12, 4)).pack(anchor="w")

show_screen("desk")
root.mainloop()