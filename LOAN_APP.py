from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import csv
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_FILE = Path("loans.csv")
BOOKS_FILE = Path("Books.csv")
EXPORT_FILE = Path("loans_export.csv")
CHART_FILE = Path("loans_by_subject.png")
LOAN_FIELDS = ("id", "copy", "member", "subject", "date", "status")
BOOKS_FILEDS =(("book_id", "title", "author", "status"))

root = tk.Tk()
root.title("LIBRARY LOAN APP")
root.geometry("860x540")
root.configure(bg="#edf4ef")
root.resizable(True, True)
LOAN_DAYS =14
loans =[]
books =[] # loan ki aik kahli list
next_seq =1 # sequence id 1 2 3 .........

badge = tk.PhotoImage(master=root, width=16, height=16)
badge.put(("blue"), to=(0, 0, 16, 16))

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

ttk.Button(report_screen, text="Pandas/NumPy Summary", command=lambda: run_check()).pack(anchor="w", pady=(0, 6))
report_box =tk.Text(report_screen, state="disabled")
report_box.pack(fill="both",expand=True)
ttk.Button(report_screen, text="BACK TO DESK", command=lambda: show_screen("desk")).pack(anchor="w" ,pady=6)

ttk.Label(chart_screen, text="Loans by Subject Chart").pack(anchor="w", pady=(0, 8))
ttk.Button(chart_screen, text="Generate Chart & Save CSV", command=lambda: generate_chart_and_csv()).pack(
    anchor="w", pady=(0, 8)
)
ttk.Button(chart_screen, text="Back to Desk", command=lambda: show_screen("desk")).pack(anchor="w")

ttk.Label(export_screen, text="Export view").pack(anchor="w", pady=(0, 8))
ttk.Button(export_screen, text="Export CSV", command=lambda: export_loans_csv()).pack(anchor="w", pady=(0, 8))
ttk.Button(export_screen, text="Back to Desk", command=lambda: show_screen("desk")).pack(anchor="w")


def compute_due_date(loan_date_str):
    try:        
        start = date.fromisoformat(loan_date_str.strip())
    except ValueError:
        return "----"
    due = start + timedelta(days=LOAN_DAYS)
    return due.isoformat()


def effective_status(loan):
    status = loan["status"]
    due = compute_due_date(loan["date"])
    if status == "Active" and due != "----" and due < date.today().isoformat():
        return "Overdue"
    return status


def format_receipt(loan):
    due = compute_due_date(loan["date"])
    status = effective_status(loan)
    return (
        f"ID: {loan['id']} | Copy: {loan['copy']} | Member: {loan['member']}\n"
        f"Date: {loan['date']} | Due: {due} | Status: {status}"
    )

def show_selected_receipt():
    selected = tree.selection()
    if not selected:
        msg_var.set("Select a loan row first.")
        return
    loan_id = tree.item(selected[0], "values")[0]
    for loan in loans:
        if loan["id"] == loan_id:
            win = tk.Toplevel(root)
            win.title("Receipt")
            ttk.Label(win, text=format_receipt(loan), padding=12).pack()
            ttk.Button(win, text="Close", command=win.destroy).pack(pady=(0, 10))
            return
        
def validate_loan_input(copy_id, member_id, loan_date_str):
    if not copy_id:
        return "Copy ID cannot be blank. Enter a Copy ID (e.g., C-01)."
    if not member_id:
        return "Member ID cannot be blank. Enter a Member ID (e.g., M-01)."
    try:
        parsed_date = date.fromisoformat(loan_date_str)
    except ValueError:
        return "Loan Date is invalid. Use YYYY-MM-DD (e.g., 2026-12-30)."
    if parsed_date > date.today():
        return "Loan Date cannot be in the future. Use today or an earlier YYYY-MM-DD date."
    for loan in loans:
        if loan["copy"].strip().lower() == copy_id.lower() and effective_status(loan) != "Returned":
            return f"Copy {copy_id} already has an open loan ({loan['id']}). Return it first."
    return ""
def run_check():
    if not DATA_FILE.exists():
        msg_var.set("Save loans.csv first.")
        return

    df = pd.read_csv(DATA_FILE, dtype=str).fillna("")
    open_loans = df[df["status"] != "Returned"]
    by_status = df.groupby("status").size().to_dict()
    by_subject = open_loans.groupby("subject").size().to_dict()

    ages = (pd.Timestamp(date.today()) - pd.to_datetime(df["date"], errors="coerce")).dropna().to_numpy(dtype=float)
    median_age = float(np.median(ages)) if ages.size else float("nan")
    p75_age = float(np.percentile(ages, 75)) if ages.size else float("nan")

    text = (
        f"Open loans: {len(open_loans)}\n"
        f"Group by status: {by_status}\n"
        f"Open by subject: {by_subject}\n"
        f"Ages (days): {ages.tolist()}\n"
        f"Median age: {median_age}\n"
        f"75th percentile age: {p75_age}\n"
    )
    print(text)

    report_box.configure(state="normal")
    report_box.delete("1.0", "end")
    report_box.insert("1.0", text)
    report_box.configure(state="disabled")

def show_subject_chart():
    if not loans:
        msg_var.set("No loans to chart.")
        return False

    counts = {}
    for r in loans:
        subj = r["subject"].strip() or "-"
        counts[subj] = counts.get(subj, 0) + 1

    plt.figure(figsize=(6, 4))
    plt.bar(list(counts.keys()), list(counts.values()))
    plt.title("Loans by Subject")
    plt.xlabel("Subject")
    plt.ylabel("Number of Loans")
    plt.tight_layout()
    plt.savefig(CHART_FILE)
    plt.show()
    return True

def export_loans_csv():
    export_fields = ("id", "copy", "member", "subject", "date", "due", "status")
    try:
        with EXPORT_FILE.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=export_fields)
            writer.writeheader()
            for r in loans:
                writer.writerow({
                    "id": r["id"],
                    "copy": r["copy"],
                    "member": r["member"],
                    "subject": r["subject"],
                    "date": r["date"],
                    "due": compute_due_date(r["date"]),
                    "status": effective_status(r),
                })
    except (OSError, csv.Error):
        msg_var.set(f"Could not export {EXPORT_FILE}.")
        return False
    msg_var.set(f"Exported {len(loans)} loans to {EXPORT_FILE}.")
    return True

def generate_chart_and_csv():
    saved_chart = show_subject_chart()
    saved_csv = export_loans_csv()
    if saved_chart and saved_csv:
        msg_var.set(f"Saved {CHART_FILE} and {EXPORT_FILE}.")
def refresh_report():
    lines = [f"{r['id']} | {r['copy']} | {r['member']} | {r['subject']} | {effective_status(r)}" for r in loans]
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
cols = ("id", "copy", "member", "subject", "date", "due", "status")
tree = ttk.Treeview(desk_screen, columns=cols, show="headings", height=10)
for col, title in zip(cols, ("ID", "Copy ID", "Member ID", "Subject", "Date", "due","Status")):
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
      due =compute_due_date(r["date"])
      status= effective_status(r)
      tree.insert("", "end", values=(r["id"], r["copy"], r["member"], r["subject"], r["date"], due, status))

def check_out():
   global next_seq
   copy_id = copy_var.get().strip()
   member_id = member_var.get().strip()
   loan_date_str = loan_date_var.get().strip() or date.today().isoformat()
   error = validate_loan_input(copy_id, member_id, loan_date_str)
   if error:
        msg_var.set(error)
        return False
   loan = {
        "id": f"L-{next_seq:03d}",
        "copy": copy_id,
        "member": member_id,
        "subject": subject_var.get().strip() or "-",
        # CHANGED: Stored the validated loan_date_str.
        "date": loan_date_str,
        "status": status_var.get(),
   }
   next_seq += 1
   loans.append(loan)
   refresh_table()
   msg_var.set(f"Added {loan['id']}.")
   return True

def clear_form():
   copy_var.set("")
   member_var.set("")
   subject_var.set("")
   loan_date_var.set(date.today().isoformat())
   status_var.set("Active")
   msg_var.set("Ready.")

ttk.Button(actions, text="Check out", command=check_out).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Clear", command=clear_form).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Receipt", command=show_selected_receipt).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Rules", command=open_rules).pack(side="right")

ttk.Label(root, textvariable=msg_var, padding=(12, 4)).pack(anchor="w")

def save_loans():
 try:
   with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
      writer = csv.DictWriter(f, fieldnames=LOAN_FIELDS)
      writer.writeheader()
      writer.writerows(loans)
 except(OSError, csv.Error) as exc:
    error=f"COULD NOT SAVE LOANS.csv SAVED RECORDS REMAIN UNCHANGED"
    msg_var.set(error)
    return False
 msg_var.set("Saved loans.csv")
 return True

def load_loans():
    global next_seq
    if not DATA_FILE.exists():
        refresh_table()
        return
    loaded = []
    try:
        with DATA_FILE.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # CHANGED: Append to loaded (not loans) so errors keep existing records.
                loaded.append({field: row.get(field, "") for field in LOAN_FIELDS})
    except (OSError, csv.Error) as exc:
        msg_var.set(f"Could not load loans.csv ({exc}). Existing records kept.")
        return
    # CHANGED: Removed early loans.clear(); replace loans only after a full successful read.
    loans[:] = loaded
    max_num = 0
    for r in loans:
        try:
            num = int(r["id"].split("-")[1])
            if num > max_num:
                max_num = num
        except (IndexError, ValueError):
            pass
    next_seq = max_num + 1
    refresh_table()
    msg_var.set(f"Loaded {len(loans)} loans.")

def save_books():
   book_fields = ("book_id", "title", "author", "status")
   with BOOKS_FILE.open("w", newline="", encoding="utf-8") as f:
      writer = csv.DictWriter(f, fieldnames=book_fields)
      writer.writeheader()
      writer.writerows(books)
    
def load_books():
   book_fields =("book_id", "title", "author", "status")
   books.clear()
   if not BOOKS_FILE.exists():
        return
   with BOOKS_FILE.open("r", newline="", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      for row in reader:
         books.append({field: row.get(field, "") for field in book_fields})

def checkout_save():
    if check_out():
     save_loans()

for widget in actions.winfo_children():
    if isinstance(widget, ttk.Button) and widget.cget("text") == "Check out":
        widget.configure(command=checkout_save)

ttk.Button(actions, text="Save CSV", command=save_loans).pack(side="left", padx=(0, 6))
ttk.Button(actions, text="Load CSV", command=load_loans).pack(side="left", padx=(0, 6))

load_books()
load_loans()
    
show_screen("desk")
root.mainloop()