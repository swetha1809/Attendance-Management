import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime

# ================== DATABASE SETUP ===================
DB_NAME = "attendance.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT UNIQUE NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            date TEXT,
            status TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ================== APP SETUP ===================
root = tk.Tk()
root.title("Sri Shakthi Attendance Management System")
root.geometry("900x600")
root.configure(bg="#003300")  # Dark green background

# ================== HEADER ===================
header_frame = tk.Frame(root, bg="#003300")
header_frame.pack(fill="x", pady=10)

title = tk.Label(
    header_frame,
    text="SRI SHAKTHI ATTENDANCE PORTAL",
    font=("Arial Black", 28, "bold"),
    fg="#FFD700",  # Gold/yellow color
    bg="#003300"
)
title.pack(pady=10)

# ================== TABS ===================
notebook = ttk.Notebook(root)
notebook.pack(pady=20, expand=True, fill="both")

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook.Tab", background="#004d00", foreground="#FFD700", padding=10, font=("Arial", 12, "bold"))
style.map("TNotebook.Tab", background=[("selected", "#006600")], foreground=[("selected", "#ffffff")])

# ---------- Tab 1: Add Student ----------
tab1 = tk.Frame(notebook, bg="#003300")
notebook.add(tab1, text="Add Student")

tk.Label(tab1, text="Student Name:", font=("Arial", 14), bg="#003300", fg="#FFD700").pack(pady=10)
name_entry = tk.Entry(tab1, font=("Arial", 14), width=30)
name_entry.pack(pady=5)

tk.Label(tab1, text="Roll Number:", font=("Arial", 14), bg="#003300", fg="#FFD700").pack(pady=10)
roll_entry = tk.Entry(tab1, font=("Arial", 14), width=30)
roll_entry.pack(pady=5)

def add_student():
    name = name_entry.get().strip()
    roll = roll_entry.get().strip()
    if not name or not roll:
        messagebox.showwarning("Warning", "All fields are required!")
        return
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO students (name, roll_no) VALUES (?, ?)", (name, roll))
        conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
        name_entry.delete(0, tk.END)
        roll_entry.delete(0, tk.END)
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number already exists!")
    conn.close()

tk.Button(tab1, text="Add Student", command=add_student, font=("Arial", 14, "bold"), bg="#FFD700", fg="#003300").pack(pady=20)

# ---------- Tab 2: Mark Attendance ----------
tab2 = tk.Frame(notebook, bg="#003300")
notebook.add(tab2, text="Mark Attendance")

tree = ttk.Treeview(tab2, columns=("ID", "Name", "Roll", "Status"), show="headings", height=15)
tree.heading("ID", text="ID")
tree.heading("Name", text="Name")
tree.heading("Roll", text="Roll No")
tree.heading("Status", text="Status")
tree.column("ID", width=50, anchor="center")
tree.column("Name", width=200)
tree.column("Roll", width=100, anchor="center")
tree.column("Status", width=100, anchor="center")
tree.pack(pady=10)

style.configure("Treeview.Heading", font=("Arial", 12, "bold"), background="#004d00", foreground="#FFD700")
style.configure("Treeview", font=("Arial", 12), background="#002200", foreground="white", fieldbackground="#002200")

def load_students():
    for row in tree.get_children():
        tree.delete(row)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    for row in cursor.fetchall():
        tree.insert("", "end", values=(row[0], row[1], row[2], ""))
    conn.close()

def mark_present():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student first!")
        return
    student_id = tree.item(selected[0])["values"][0]
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                   (student_id, datetime.date.today().isoformat(), "Present"))
    conn.commit()
    conn.close()
    messagebox.showinfo("Marked", "Marked as Present!")

def mark_absent():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student first!")
        return
    student_id = tree.item(selected[0])["values"][0]
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                   (student_id, datetime.date.today().isoformat(), "Absent"))
    conn.commit()
    conn.close()
    messagebox.showinfo("Marked", "Marked as Absent!")

btn_frame = tk.Frame(tab2, bg="#003300")
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Load Students", command=load_students, bg="#FFD700", fg="#003300", font=("Arial", 12, "bold"), width=15).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Mark Present", command=mark_present, bg="#00cc00", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Mark Absent", command=mark_absent, bg="#cc0000", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=2, padx=5)

# ---------- Tab 3: View Report ----------
tab3 = tk.Frame(notebook, bg="#003300")
notebook.add(tab3, text="Attendance Report")

report_tree = ttk.Treeview(tab3, columns=("Name", "Roll", "Date", "Status"), show="headings", height=15)
report_tree.heading("Name", text="Name")
report_tree.heading("Roll", text="Roll No")
report_tree.heading("Date", text="Date")
report_tree.heading("Status", text="Status")
report_tree.pack(pady=10, fill="x")

def load_report():
    for row in report_tree.get_children():
        report_tree.delete(row)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT s.name, s.roll_no, a.date, a.status
        FROM students s
        JOIN attendance a ON s.id = a.student_id
        ORDER BY a.date DESC
    ''')
    for row in cursor.fetchall():
        report_tree.insert("", "end", values=row)
    conn.close()

tk.Button(tab3, text="Refresh Report", command=load_report, bg="#FFD700", fg="#003300", font=("Arial", 12, "bold"), width=20).pack(pady=10)

# ================== RUN ===================
root.mainloop()
