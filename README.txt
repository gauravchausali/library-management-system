LIBRARY MANAGEMENT SYSTEM — C BACKEND + PYTHON TKINTER GUI

FILES
- library_backend.c: C backend and exported functions.
- library_gui.py: Python Tkinter desktop GUI.
- books.dat, students.dat, issues.dat: created automatically by the C backend.

REQUIREMENTS
- Windows 10/11
- Python 3.10+ (Tkinter is included with standard Windows Python installations)
- GCC/MinGW-w64 compiler

BUILD THE C DLL
Open Command Prompt in this folder and run:
    gcc -shared -o library_backend.dll library_backend.c

RUN THE GUI
    python library_gui.py

Keep library_backend.dll and library_gui.py in the same folder. Run the program with
this folder as the working directory so the .dat files are created here.

FEATURES
1. Dashboard with book/student/issue/overdue counts
2. Add, list, search and remove books
3. Student registration with automatically generated Student IDs
4. View registered students
5. Issue books to registered students
6. Return books
7. 14-day loan period and Rs. 10 per overdue day fine
8. Issued-book list with current estimated fine
9. Student Portal: enter Student ID to view their currently issued books, issue dates,
   due dates, days remaining/overdue status and current estimated fines

IMPORTANT
- Back up books.dat, students.dat and issues.dat regularly.
- Do not run multiple copies simultaneously while editing records.
- The previous console version used C structures containing time_t values. This version
  uses a C API structure with long long timestamps. Back up any old .dat files before
  testing; do not mix databases from different versions unless their layouts have been
  verified. The safest first run is with a fresh data folder.
- The GUI is a frontend only. All library operations and data storage are performed by C.
