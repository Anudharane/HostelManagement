import tkinter as tk
from tkinter import simpledialog, messagebox

root = tk.Tk()
root.withdraw()

# Simple login dialog
result = simpledialog.askstring("Login", "Enter username (hostel):", show='*')

if result == "hostel":
    messagebox.showinfo("Success", "Login successful!\nNow run the full application.")
else:
    messagebox.showerror("Failed", "Wrong password")

root.destroy()

# After simple dialog works, launch the full app
print("If you saw the login dialog above, the GUI is working!")
print("Now launching full Hostel Management System...")

from HostelManagement import main
main()
