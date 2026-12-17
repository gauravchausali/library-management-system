import ctypes
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DLL_PATH = os.path.join(BASE_DIR, "library_backend.dll")


class Book(ctypes.Structure):
    _fields_ = [("id", ctypes.c_int), ("bookName", ctypes.c_char * 50),
                ("authorName", ctypes.c_char * 50), ("date", ctypes.c_char * 12)]


class Student(ctypes.Structure):
    _fields_ = [("studentId", ctypes.c_int), ("sName", ctypes.c_char * 50),
                ("sClass", ctypes.c_char * 50), ("sRoll", ctypes.c_int)]


class Issue(ctypes.Structure):
    _fields_ = [("bookId", ctypes.c_int), ("studentId", ctypes.c_int),
                ("issueDate", ctypes.c_longlong), ("dueDate", ctypes.c_longlong)]


def decode(value):
    return value.decode("utf-8", errors="replace").rstrip("\x00")


def date_text(timestamp):
    try:
        return datetime.fromtimestamp(timestamp).strftime("%d/%m/%Y")
    except (ValueError, OSError, OverflowError):
        return "Unknown"


def status_text(due):
    seconds = due - datetime.now().timestamp()
    if seconds < 0:
        days = int((-seconds + 86399) // 86400)
        return f"Overdue by {days} day(s)"
    days = int(seconds // 86400) + 1
    return f"{days} day(s) left"


class Backend:
    def __init__(self):
        if not os.path.isfile(DLL_PATH):
            raise FileNotFoundError("library_backend.dll is missing. Compile library_backend.c first.")
        self.lib = ctypes.CDLL(DLL_PATH)
        self._set_signatures()
        self.lib.api_init()

    def _set_signatures(self):
        L = self.lib
        L.api_add_book.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p]
        L.api_add_book.restype = ctypes.c_int
        L.api_book_count.restype = ctypes.c_int
        L.api_get_book.argtypes = [ctypes.c_int, ctypes.POINTER(Book)]
        L.api_get_book.restype = ctypes.c_int
        L.api_get_book_by_id.argtypes = [ctypes.c_int, ctypes.POINTER(Book)]
        L.api_get_book_by_id.restype = ctypes.c_int
        L.api_remove_book.argtypes = [ctypes.c_int]
        L.api_remove_book.restype = ctypes.c_int

        L.api_register_student.argtypes = [ctypes.c_char_p, ctypes.c_char_p,
                                           ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
        L.api_register_student.restype = ctypes.c_int
        L.api_student_count.restype = ctypes.c_int
        L.api_get_student.argtypes = [ctypes.c_int, ctypes.POINTER(Student)]
        L.api_get_student.restype = ctypes.c_int
        L.api_get_student_by_id.argtypes = [ctypes.c_int, ctypes.POINTER(Student)]
        L.api_get_student_by_id.restype = ctypes.c_int

        L.api_issue_book.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_longlong)]
        L.api_issue_book.restype = ctypes.c_int
        L.api_issue_count.restype = ctypes.c_int
        L.api_get_issue.argtypes = [ctypes.c_int, ctypes.POINTER(Issue)]
        L.api_get_issue.restype = ctypes.c_int
        L.api_student_issue_count.argtypes = [ctypes.c_int]
        L.api_student_issue_count.restype = ctypes.c_int
        L.api_get_student_issue.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(Issue)]
        L.api_get_student_issue.restype = ctypes.c_int

        L.api_return_book.argtypes = [ctypes.c_int, ctypes.c_int,
                                      ctypes.POINTER(ctypes.c_longlong),
                                      ctypes.POINTER(ctypes.c_longlong)]
        L.api_return_book.restype = ctypes.c_int
        L.api_current_fine.argtypes = [ctypes.c_longlong]
        L.api_current_fine.restype = ctypes.c_longlong
        L.api_loan_days.restype = ctypes.c_int
        L.api_fine_per_day.restype = ctypes.c_int

    def books(self):
        rows = []
        for i in range(self.lib.api_book_count()):
            item = Book()
            if self.lib.api_get_book(i, ctypes.byref(item)):
                rows.append(item)
        return rows

    def students(self):
        rows = []
        for i in range(self.lib.api_student_count()):
            item = Student()
            if self.lib.api_get_student(i, ctypes.byref(item)):
                rows.append(item)
        return rows

    def issues(self):
        rows = []
        for i in range(self.lib.api_issue_count()):
            item = Issue()
            if self.lib.api_get_issue(i, ctypes.byref(item)):
                rows.append(item)
        return rows


class LibraryApp:
    BG = "#F3F6FB"
    NAV = "#17243A"
    BLUE = "#356AE6"
    TEXT = "#1D2939"
    MUTED = "#667085"
    WHITE = "#FFFFFF"

    def __init__(self, root, backend):
        self.root, self.db = root, backend
        self.root.title("Library Management System")
        self.root.geometry("1180x760")
        self.root.minsize(980, 640)
        self.root.configure(bg=self.BG)
        self._style()
        self._shell()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#E8EEF8", foreground=self.TEXT)
        style.configure("TEntry", padding=8)
        style.configure("TButton", padding=8, font=("Segoe UI", 10))

    def _add_logo(self):
        """Show logo.png at the top of the sidebar and use it as the window icon."""
        try:
            full = tk.PhotoImage(file=os.path.join(BASE_DIR, "logo.png"))
            self.root.iconphoto(True, full)
            step = max(1, round(full.width() / 110))
            self.logo_img = full.subsample(step, step)  # keep a reference
            tk.Label(self.sidebar, image=self.logo_img, bg=self.NAV).pack(pady=(22, 0))
        except tk.TclError:
            pass  # logo.png missing: run without a logo

    def _shell(self):
        self.sidebar = tk.Frame(self.root, bg=self.NAV, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._add_logo()
        tk.Label(self.sidebar, text="LIBRARY", bg=self.NAV, fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=22, pady=(12, 2))
        tk.Label(self.sidebar, text="MANAGEMENT SYSTEM", bg=self.NAV, fg="#A9B8D0",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=23, pady=(0, 24))
        nav = [("Dashboard", self.show_dashboard), ("Books", self.show_books),
               ("Search Book", self.show_search), ("Register Student", self.show_register),
               ("Students", self.show_students), ("Issue Book", self.show_issue),
               ("Return Book", self.show_return), ("Issued Books", self.show_issued),
               ("Student Portal", self.show_student_portal)]
        for label, command in nav:
            tk.Button(self.sidebar, text="  " + label, command=command, anchor="w",
                      relief="flat", bd=0, cursor="hand2", bg=self.NAV, fg="#E7EDF7",
                      activebackground="#2B3D5B", activeforeground="white",
                      font=("Segoe UI", 10), padx=15, pady=10).pack(fill="x", padx=10, pady=2)
        self.main = tk.Frame(self.root, bg=self.BG)
        self.main.pack(side="left", fill="both", expand=True)

    def clear(self):
        for child in self.main.winfo_children():
            child.destroy()

    def header(self, title, subtitle=""):
        frame = tk.Frame(self.main, bg=self.BG)
        frame.pack(fill="x", padx=30, pady=(25, 18))
        tk.Label(frame, text=title, bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(frame, text=subtitle, bg=self.BG, fg=self.MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

    def panel(self, parent=None):
        parent = parent or self.main
        frame = tk.Frame(parent, bg=self.WHITE, highlightbackground="#E4EAF2", highlightthickness=1)
        frame.pack(fill="x", padx=30, pady=10)
        return frame

    def tree(self, parent, columns, headings, widths):
        wrap = tk.Frame(parent, bg=self.WHITE)
        wrap.pack(fill="both", expand=True, padx=30, pady=(5, 24))
        table = ttk.Treeview(wrap, columns=columns, show="headings")
        for col, heading, width in zip(columns, headings, widths):
            table.heading(col, text=heading)
            table.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return table

    def add_form(self, parent, fields, callback, dialog=None):
        form = tk.Frame(parent, bg=self.WHITE)
        form.pack(fill="x", padx=24, pady=20)
        entries = {}
        for label, key in fields:
            tk.Label(form, text=label, bg=self.WHITE, fg=self.TEXT,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(7, 4))
            entry = ttk.Entry(form)
            entry.pack(fill="x", pady=(0, 5))
            entries[key] = entry
        def submit():
            values = {key: widget.get().strip() for key, widget in entries.items()}
            if any(not v for v in values.values()):
                messagebox.showwarning("Missing information", "Please complete all fields.", parent=dialog or self.root)
                return
            callback(values, dialog)
        ttk.Button(form, text="Submit", command=submit).pack(anchor="w", pady=16)

    def dialog(self, title, fields, callback):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("430x390")
        win.configure(bg=self.WHITE)
        win.transient(self.root)
        win.grab_set()
        self.add_form(win, fields, callback, win)

    def show_dashboard(self):
        self.clear()
        self.header("Dashboard", "Overview of your library")
        books, students, issues = self.db.books(), self.db.students(), self.db.issues()
        issued_ids = {r.bookId for r in issues}
        overdue = sum(1 for r in issues if r.dueDate < datetime.now().timestamp())
        cards = tk.Frame(self.main, bg=self.BG)
        cards.pack(fill="x", padx=25)
        data = [("Total Books", len(books), self.BLUE),
                ("Available", len(books)-len(issued_ids), "#15966B"),
                ("Issued", len(issues), "#D97706"),
                ("Students", len(students), "#7557C8"),
                ("Overdue", overdue, "#D14343")]
        for title, value, color in data:
            card = tk.Frame(cards, bg=self.WHITE, highlightbackground="#E4EAF2", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(card, text=title, bg=self.WHITE, fg=self.MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(13, 3))
            tk.Label(card, text=str(value), bg=self.WHITE, fg=color,
                     font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=12, pady=(0, 13))
        tk.Label(self.main, text="Currently issued books", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=30, pady=(24, 8))
        table = self.tree(self.main, ("book", "student", "issued", "due", "status"),
                          ("Book", "Student ID", "Issue Date", "Due Date", "Status"),
                          (250, 110, 130, 130, 180))
        for r in issues[::-1][:12]:
            b, s = Book(), Student()
            self.db.lib.api_get_book_by_id(r.bookId, ctypes.byref(b))
            self.db.lib.api_get_student_by_id(r.studentId, ctypes.byref(s))
            table.insert("", "end", values=(decode(b.bookName), r.studentId,
                          date_text(r.issueDate), date_text(r.dueDate), status_text(r.dueDate)))

    def show_books(self):
        self.clear()
        self.header("Books", "Add, view and remove books")
        bar = tk.Frame(self.main, bg=self.BG)
        bar.pack(fill="x", padx=30, pady=(0, 12))
        ttk.Button(bar, text="Add Book", command=lambda: self.dialog("Add Book", [
            ("Book ID", "id"), ("Book Name", "name"), ("Author Name", "author")], self.submit_add_book)).pack(side="left", padx=(0, 8))
        table = self.tree(self.main, ("id", "name", "author", "date", "status"),
                          ("Book ID", "Book Name", "Author", "Date Added", "Status"),
                          (85, 240, 210, 120, 110))
        ttk.Button(bar, text="Remove Selected", command=lambda: self.remove_selected(table)).pack(side="left")
        issued = {r.bookId for r in self.db.issues()}
        for b in self.db.books():
            table.insert("", "end", values=(b.id, decode(b.bookName), decode(b.authorName),
                          decode(b.date), "Issued" if b.id in issued else "Available"))

    def submit_add_book(self, values, win):
        try:
            result = self.db.lib.api_add_book(int(values["id"]), values["name"].encode("utf-8"), values["author"].encode("utf-8"))
        except ValueError:
            messagebox.showerror("Invalid ID", "Book ID must be a number.", parent=win)
            return
        msgs = {1: "Book added successfully.", 2: "Enter a valid ID, name and author.",
                3: "That Book ID already exists.", -1: "Could not save the book."}
        if result == 1:
            messagebox.showinfo("Success", msgs[result], parent=win)
            win.destroy()
            self.show_books()
        else:
            messagebox.showerror("Unable to add book", msgs.get(result, "Unexpected error."), parent=win)

    def remove_selected(self, table):
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Select a book", "Select a book first.")
            return
        values = table.item(selected[0], "values")
        book_id = int(values[0])
        if not messagebox.askyesno("Confirm", f"Remove '{values[1]}'?"):
            return
        result = self.db.lib.api_remove_book(book_id)
        msgs = {1: "Book removed.", 0: "Book not found.", 3: "This book is currently issued. Return it first.", -1: "Database update failed."}
        if result == 1:
            messagebox.showinfo("Success", msgs[result])
        else:
            messagebox.showerror("Cannot remove", msgs.get(result, "Unexpected error."))
        self.show_books()

    def show_search(self):
        self.clear()
        self.header("Search Book", "Find a book using its Book ID")
        panel = self.panel()
        row = tk.Frame(panel, bg=self.WHITE)
        row.pack(fill="x", padx=20, pady=18)
        tk.Label(row, text="Book ID", bg=self.WHITE, fg=self.TEXT).pack(side="left")
        entry = ttk.Entry(row, width=20)
        entry.pack(side="left", padx=12)
        result_label = tk.Label(panel, text="", bg=self.WHITE, fg=self.TEXT,
                                justify="left", font=("Segoe UI", 11))
        result_label.pack(anchor="w", padx=22, pady=(0, 20))
        def search():
            try: book_id = int(entry.get())
            except ValueError:
                messagebox.showerror("Invalid ID", "Enter a numeric Book ID.")
                return
            b = Book()
            if self.db.lib.api_get_book_by_id(book_id, ctypes.byref(b)):
                issued = any(x.bookId == book_id for x in self.db.issues())
                result_label.config(text=f"Book ID: {b.id}\nBook Name: {decode(b.bookName)}\nAuthor: {decode(b.authorName)}\nDate Added: {decode(b.date)}\nStatus: {'Issued' if issued else 'Available'}")
            else:
                result_label.config(text="No book found with that ID.")
        ttk.Button(row, text="Search", command=search).pack(side="left")

    def show_register(self):
        self.clear()
        self.header("Register Student", "Register a student and generate a unique Student ID")
        panel = self.panel()
        self.add_form(panel, [("Student Name", "name"), ("Class / Course", "class"), ("Roll Number", "roll")], self.submit_register)

    def submit_register(self, values, win):
        try: roll = int(values["roll"])
        except ValueError:
            messagebox.showerror("Invalid roll number", "Roll Number must be numeric.")
            return
        new_id = ctypes.c_int()
        result = self.db.lib.api_register_student(values["name"].encode("utf-8"), values["class"].encode("utf-8"), roll, ctypes.byref(new_id))
        if result == 1:
            messagebox.showinfo("Registration successful", f"Student registered.\n\nYour Student ID is: {new_id.value}\n\nPlease save this ID.")
            self.show_students()
        else:
            messagebox.showerror("Registration failed", "Could not save student details.")

    def show_students(self):
        self.clear()
        self.header("Students", "All registered students")
        table = self.tree(self.main, ("id", "name", "class", "roll"),
                          ("Student ID", "Student Name", "Class", "Roll Number"), (110, 240, 170, 120))
        for s in self.db.students():
            table.insert("", "end", values=(s.studentId, decode(s.sName), decode(s.sClass), s.sRoll))

    def show_issue(self):
        self.clear()
        self.header("Issue Book", "Issue an available book to a registered student")
        panel = self.panel()
        self.add_form(panel, [("Book ID", "book"), ("Student ID", "student")], self.submit_issue)

    def submit_issue(self, values, win):
        try: book_id, student_id = int(values["book"]), int(values["student"])
        except ValueError:
            messagebox.showerror("Invalid input", "Book ID and Student ID must be numbers.")
            return
        due = ctypes.c_longlong()
        result = self.db.lib.api_issue_book(book_id, student_id, ctypes.byref(due))
        msgs = {1: f"Book issued successfully.\n\nReturn date: {date_text(due.value)}",
                2: "Book ID was not found.", 3: "Student ID was not found. Register first.",
                4: "This book is already issued.", -1: "Database error while issuing the book."}
        if result == 1:
            messagebox.showinfo("Book issued", msgs[result])
            self.show_issue()
        else:
            messagebox.showerror("Unable to issue", msgs.get(result, "Unexpected error."))

    def show_return(self):
        self.clear()
        self.header("Return Book", "Return a book and calculate the late fine")
        panel = self.panel()
        self.add_form(panel, [("Book ID", "book"), ("Student ID", "student")], self.submit_return)

    def submit_return(self, values, win):
        try: book_id, student_id = int(values["book"]), int(values["student"])
        except ValueError:
            messagebox.showerror("Invalid input", "Book ID and Student ID must be numbers.")
            return
        days, fine = ctypes.c_longlong(), ctypes.c_longlong()
        result = self.db.lib.api_return_book(book_id, student_id, ctypes.byref(days), ctypes.byref(fine))
        if result == 1:
            messagebox.showinfo("Book returned", f"Book returned successfully.\n\nOverdue days: {days.value}\nFine per day: ₹{self.db.lib.api_fine_per_day()}\nTotal fine: ₹{fine.value}")
            self.show_return()
        elif result == 0:
            messagebox.showerror("Record not found", "No matching issued-book record was found.")
        else:
            messagebox.showerror("Return failed", "Could not update the issue database.")

    def show_issued(self):
        self.clear()
        self.header("Issued Books", "All books currently issued to students, with estimated fines")
        table = self.tree(self.main, ("bookid", "book", "studentid", "student", "issued", "due", "fine"),
                          ("Book ID", "Book Name", "Student ID", "Student Name", "Issue Date", "Due Date", "Current Fine"),
                          (70, 160, 85, 135, 105, 105, 100))
        for r in self.db.issues():
            b, s = Book(), Student()
            self.db.lib.api_get_book_by_id(r.bookId, ctypes.byref(b))
            self.db.lib.api_get_student_by_id(r.studentId, ctypes.byref(s))
            fine = self.db.lib.api_current_fine(r.dueDate)
            table.insert("", "end", values=(r.bookId, decode(b.bookName), r.studentId,
                          decode(s.sName), date_text(r.issueDate), date_text(r.dueDate), f"₹{fine}"))

    def show_student_portal(self):
        self.clear()
        self.header("Student Portal", "Enter your Student ID to view your issued books, due dates and fines")
        panel = self.panel()
        row = tk.Frame(panel, bg=self.WHITE)
        row.pack(fill="x", padx=20, pady=18)
        tk.Label(row, text="Student ID", bg=self.WHITE, fg=self.TEXT).pack(side="left")
        entry = ttk.Entry(row, width=22)
        entry.pack(side="left", padx=12)
        result_frame = tk.Frame(self.main, bg=self.BG)
        result_frame.pack(fill="both", expand=True)
        def lookup():
            for child in result_frame.winfo_children(): child.destroy()
            try: sid = int(entry.get())
            except ValueError:
                messagebox.showerror("Invalid ID", "Enter a numeric Student ID.")
                return
            s = Student()
            if not self.db.lib.api_get_student_by_id(sid, ctypes.byref(s)):
                messagebox.showerror("Not found", "Student ID was not found.")
                return
            tk.Label(result_frame, text=f"Welcome, {decode(s.sName)}", bg=self.BG, fg=self.TEXT,
                     font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=30, pady=(8, 2))
            tk.Label(result_frame, text=f"Student ID: {s.studentId}   •   Class: {decode(s.sClass)}   •   Roll: {s.sRoll}",
                     bg=self.BG, fg=self.MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=30, pady=(0, 12))
            table = self.tree(result_frame, ("id", "book", "issue", "due", "status", "fine"),
                              ("Book ID", "Book Name", "Issue Date", "Due Date", "Status", "Current Fine"),
                              (75, 175, 115, 115, 170, 105))
            count = self.db.lib.api_student_issue_count(sid)
            for i in range(count):
                r = Issue()
                if self.db.lib.api_get_student_issue(sid, i, ctypes.byref(r)):
                    b = Book()
                    self.db.lib.api_get_book_by_id(r.bookId, ctypes.byref(b))
                    fine = self.db.lib.api_current_fine(r.dueDate)
                    table.insert("", "end", values=(r.bookId, decode(b.bookName), date_text(r.issueDate),
                                  date_text(r.dueDate), status_text(r.dueDate), f"₹{fine}"))
            if count == 0:
                tk.Label(result_frame, text="You currently have no issued books.", bg=self.BG,
                         fg=self.MUTED, font=("Segoe UI", 11)).pack(anchor="w", padx=30, pady=12)
        ttk.Button(row, text="View My Books", command=lookup).pack(side="left")


def main():
    os.chdir(BASE_DIR)  # Keep the shared .dat files beside the project files.
    try:
        backend = Backend()
    except Exception as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("C backend not ready", f"{exc}\n\nCompile library_backend.c and put library_backend.dll beside library_gui.py.")
        root.destroy()
        return
    root = tk.Tk()
    LibraryApp(root, backend)
    root.mainloop()


if __name__ == "__main__":
    main()
