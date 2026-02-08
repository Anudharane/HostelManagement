import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import traceback
from datetime import datetime
from typing import List, Dict, Optional
from tkinter import font as tkFont

class Student:
    def __init__(self, student_id: str, name: str, email: str, phone: str):
        self.student_id = student_id
        self.name = name
        self.email = email
        self.phone = phone
        self.room_number = None
        self.check_in_date = None
        self.fees_paid = 0.0
        self.payment_history = []  # List of {amount, date, description}

class Room:
    def __init__(self, room_number: int, capacity: int, room_type: str, rent: float):
        self.room_number = room_number
        self.capacity = capacity
        self.room_type = room_type
        self.rent = rent
        self.occupants: List[str] = []

class HostelManagementSystem:
    def __init__(self, data_file: str = "hostel_data.json"):
        self.data_file = data_file
        self.students: Dict[str, Student] = {}
        self.rooms: Dict[int, Room] = {}
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for student_data in data.get('students', []):
                        student = Student(
                            student_data['student_id'],
                            student_data['name'],
                            student_data['email'],
                            student_data['phone']
                        )
                        student.room_number = student_data.get('room_number')
                        student.check_in_date = student_data.get('check_in_date')
                        student.fees_paid = student_data.get('fees_paid', 0.0)
                        student.payment_history = student_data.get('payment_history', [])
                        self.students[student.student_id] = student

                    for room_data in data.get('rooms', []):
                        room = Room(
                            room_data['room_number'],
                            room_data['capacity'],
                            room_data['room_type'],
                            room_data['rent']
                        )
                        room.occupants = room_data.get('occupants', [])
                        self.rooms[room.room_number] = room
            except Exception as e:
                print(f"Error loading data: {e}")

    def save_data(self):
        data = {
            'students': [
                {
                    'student_id': s.student_id,
                    'name': s.name,
                    'email': s.email,
                    'phone': s.phone,
                    'room_number': s.room_number,
                    'check_in_date': s.check_in_date,
                    'fees_paid': s.fees_paid,
                    'payment_history': s.payment_history
                }
                for s in self.students.values()
            ],
            'rooms': [
                {
                    'room_number': r.room_number,
                    'capacity': r.capacity,
                    'room_type': r.room_type,
                    'rent': r.rent,
                    'occupants': r.occupants
                }
                for r in self.rooms.values()
            ]
        }
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

    def add_student(self, student_id: str, name: str, email: str, phone: str) -> bool:
        if student_id in self.students:
            return False
        self.students[student_id] = Student(student_id, name, email, phone)
        self.save_data()
        return True

    def add_room(self, room_number: int, capacity: int, room_type: str, rent: float) -> bool:
        if room_number in self.rooms:
            return False
        self.rooms[room_number] = Room(room_number, capacity, room_type, rent)
        self.save_data()
        return True

    def allocate_room(self, student_id: str, room_number: int) -> bool:
        if student_id not in self.students or room_number not in self.rooms:
            return False
        
        student = self.students[student_id]
        room = self.rooms[room_number]

        if len(room.occupants) >= room.capacity or student.room_number is not None:
            return False

        student.room_number = room_number
        student.check_in_date = datetime.now().strftime("%Y-%m-%d")
        room.occupants.append(student_id)
        self.save_data()
        return True

    def deallocate_room(self, student_id: str) -> bool:
        if student_id not in self.students:
            return False
        
        student = self.students[student_id]
        if student.room_number is None:
            return False

        room = self.rooms[student.room_number]
        room.occupants.remove(student_id)
        student.room_number = None
        student.check_in_date = None
        self.save_data()
        return True

    def collect_fees(self, student_id: str, amount: float) -> bool:
        if student_id not in self.students:
            return False
        self.students[student_id].fees_paid += amount
        # Add to payment history
        payment_record = {
            'amount': amount,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'description': 'Monthly Fee'
        }
        self.students[student_id].payment_history.append(payment_record)
        self.save_data()
        return True

    def delete_student(self, student_id: str) -> bool:
        if student_id not in self.students:
            return False
        if self.students[student_id].room_number is not None:
            self.deallocate_room(student_id)
        del self.students[student_id]
        self.save_data()
        return True

    def delete_room(self, room_number: int) -> bool:
        if room_number not in self.rooms:
            return False
        if self.rooms[room_number].occupants:
            return False
        del self.rooms[room_number]
        self.save_data()
        return True


class HostelManagementGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hostel Management System")
        self.root.geometry("1200x850")
        
        # Modern color scheme
        self.PRIMARY_COLOR = "#1E293B"      # Dark blue-gray
        self.SECONDARY_COLOR = "#0EA5E9"    # Bright blue
        self.ACCENT_COLOR = "#FF6B6B"       # Red
        self.SUCCESS_COLOR = "#10B981"      # Green
        self.WARNING_COLOR = "#F59E0B"      # Amber
        self.BG_COLOR = "#F8FAFC"           # Light background
        self.CARD_BG = "#FFFFFF"            # White cards
        self.FG_COLOR = "#1E293B"           # Dark text
        self.BORDER_COLOR = "#E2E8F0"       # Light border
        self.HOVER_COLOR = "#0D8FC4"        # Darker blue on hover
        
        self.root.config(bg=self.BG_COLOR)
        
        # Configure styles
        self.setup_styles()
        
        self.system = HostelManagementSystem()
        
        # Create header
        self.create_header()
        
        # Create main container
        main_container = ttk.Frame(root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create left sidebar
        self.sidebar = tk.Frame(main_container, bg=self.PRIMARY_COLOR, width=180)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        self.sidebar.pack_propagate(False)
        
        # Create right content area
        self.content_frame = ttk.Frame(main_container)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Create tab frames (initially hidden)
        self.student_frame = ttk.Frame(self.content_frame)
        self.room_frame = ttk.Frame(self.content_frame)
        self.allocation_frame = ttk.Frame(self.content_frame)
        self.monthly_plan_frame = ttk.Frame(self.content_frame)
        self.payment_history_frame = ttk.Frame(self.content_frame)
        self.report_frame = ttk.Frame(self.content_frame)
        self.receipt_frame = ttk.Frame(self.content_frame)
        
        # Setup sidebar navigation
        self.setup_sidebar()
        
        # Setup tab contents
        self.setup_student_tab()
        self.setup_room_tab()
        self.setup_allocation_tab()
        self.setup_monthly_plan_tab()
        self.setup_payment_history_tab()
        self.setup_receipt_tab()
        self.setup_report_tab()
        
        # Show student tab by default
        self.show_tab('student')

    def setup_styles(self):
        """Configure custom styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TNotebook', background=self.BG_COLOR)
        style.configure('TNotebook.Tab', padding=[20, 10])
        style.configure('TFrame', background=self.BG_COLOR)
        style.configure('Card.TFrame', background=self.CARD_BG, relief=tk.FLAT)
        style.configure('TLabelFrame', background=self.CARD_BG, foreground=self.FG_COLOR, 
                       borderwidth=1, relief=tk.FLAT, padding=15)
        style.configure('TLabel', background=self.CARD_BG, foreground=self.FG_COLOR, font=('Segoe UI', 10))
        style.configure('Title.TLabel', background=self.CARD_BG, foreground=self.PRIMARY_COLOR, 
                       font=('Segoe UI', 14, 'bold'))
        style.configure('Header.TLabel', background=self.PRIMARY_COLOR, foreground='white', 
                       font=('Segoe UI', 16, 'bold'), padding=10)
        
        # Enhanced Entry styling with borders
        style.configure('TEntry', fieldbackground=self.CARD_BG, background=self.CARD_BG, 
                       foreground=self.FG_COLOR, font=('Segoe UI', 10), padding=5)
        
        # Modern button styling
        style.configure('TButton', font=('Segoe UI', 10, 'bold'), padding=8, 
                       background=self.SECONDARY_COLOR, foreground='white')
        style.map('TButton',
                  background=[('active', self.HOVER_COLOR), ('pressed', self.PRIMARY_COLOR)],
                  foreground=[('active', 'white')])
        
        # Custom button styles
        style.configure('Success.TButton', background=self.SUCCESS_COLOR)
        style.map('Success.TButton',
                  background=[('active', '#059669'), ('pressed', '#047857')])
        
        style.configure('Danger.TButton', background=self.ACCENT_COLOR)
        style.map('Danger.TButton',
                  background=[('active', '#DC2626'), ('pressed', '#991B1B')])

        # Primary/secondary button styles for visibility across platforms
        style.configure('Primary.TButton', background=self.PRIMARY_COLOR, foreground='white')
        style.map('Primary.TButton',
              background=[('active', self.HOVER_COLOR), ('pressed', self.PRIMARY_COLOR)],
              foreground=[('active', 'white')])

        style.configure('Secondary.TButton', background=self.SECONDARY_COLOR, foreground='white')
        style.map('Secondary.TButton',
              background=[('active', self.HOVER_COLOR), ('pressed', self.PRIMARY_COLOR)],
              foreground=[('active', 'white')])

        # Sidebar button style for consistent left-menu appearance
        style.configure('Sidebar.TButton', background=self.PRIMARY_COLOR, foreground='white',
                font=('Segoe UI', 10, 'bold'), padding=(12, 12), anchor='w')
        style.map('Sidebar.TButton',
              background=[('active', self.HOVER_COLOR), ('pressed', self.PRIMARY_COLOR)],
              foreground=[('active', 'white')])
        # Active sidebar style when a tab is selected
        style.configure('SidebarActive.TButton', background=self.SECONDARY_COLOR, foreground='white',
                font=('Segoe UI', 10, 'bold'), padding=(12, 12), anchor='w')
        style.map('SidebarActive.TButton',
              background=[('active', self.SECONDARY_COLOR), ('pressed', self.PRIMARY_COLOR)],
              foreground=[('active', 'white')])
        
        # Treeview styling with modern look
        style.configure('Treeview', background=self.CARD_BG, foreground=self.FG_COLOR,
                       fieldbackground=self.CARD_BG, font=('Segoe UI', 9),
                       borderwidth=0, relief='flat')
        style.configure('Treeview.Heading', background=self.PRIMARY_COLOR, foreground='white',
                       font=('Segoe UI', 10, 'bold'), borderwidth=0)
        style.map('Treeview', background=[('selected', self.SECONDARY_COLOR)])
        style.map('Treeview.Heading', background=[('active', self.PRIMARY_COLOR)])

    def setup_sidebar(self):
        """Setup left sidebar navigation"""
        sidebar_title = tk.Label(self.sidebar, text="MENU", font=('Segoe UI', 12, 'bold'),
                                bg=self.PRIMARY_COLOR, fg='white', pady=15)
        sidebar_title.pack(fill=tk.X)
        
        # Navigation buttons (plain labels to avoid emoji/encoding issues)
        nav_items = [
            ('Students', 'student'),
            ('Rooms', 'room'),
            ('Allocation', 'allocation'),
            ('Monthly Plan', 'monthly_plan'),
            ('Payment History', 'payment_history'),
            ('Receipts', 'receipt'),
            ('Reports', 'report')
        ]

        self.nav_buttons = {}

        for label, tab_name in nav_items:
            btn = ttk.Button(self.sidebar, text=label, style='Sidebar.TButton', width=20,
                             command=lambda t=tab_name: self.show_tab(t))
            btn.pack(fill=tk.X, padx=6, pady=6)
            self.nav_buttons[tab_name] = btn
        
        # Store current tab
        self.current_tab = None

    def show_tab(self, tab_name):
        """Show selected tab and hide others"""
        # Hide all frames
        self.student_frame.pack_forget()
        self.room_frame.pack_forget()
        self.allocation_frame.pack_forget()
        self.monthly_plan_frame.pack_forget()
        self.payment_history_frame.pack_forget()
        self.receipt_frame.pack_forget()
        self.report_frame.pack_forget()
        
        # Update sidebar button styles to reflect the active tab
        for btn_name, btn in self.nav_buttons.items():
            try:
                if btn_name == tab_name:
                    btn.config(style='SidebarActive.TButton')
                else:
                    btn.config(style='Sidebar.TButton')
            except Exception:
                # Fallback for any legacy tk.Buttons
                try:
                    if btn_name == tab_name:
                        btn.config(bg=self.SECONDARY_COLOR, fg='white')
                    else:
                        btn.config(bg=self.PRIMARY_COLOR, fg='white')
                except Exception:
                    pass
        
        # Show selected frame
        if tab_name == 'student':
            self.student_frame.pack(fill=tk.BOTH, expand=True)
        elif tab_name == 'room':
            self.room_frame.pack(fill=tk.BOTH, expand=True)
        elif tab_name == 'allocation':
            self.allocation_frame.pack(fill=tk.BOTH, expand=True)
        elif tab_name == 'monthly_plan':
            self.monthly_plan_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_monthly_plan_list()
        elif tab_name == 'payment_history':
            self.payment_history_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_payment_history_list()
        elif tab_name == 'receipt':
            self.receipt_frame.pack(fill=tk.BOTH, expand=True)
            self.refresh_receipt_list()
        elif tab_name == 'report':
            self.report_frame.pack(fill=tk.BOTH, expand=True)
        
        self.current_tab = tab_name


    def create_header(self):
        """Create attractive modern header"""
        header_frame = tk.Frame(self.root, bg=self.PRIMARY_COLOR, height=90)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Left content frame
        left_frame = tk.Frame(header_frame, bg=self.PRIMARY_COLOR)
        left_frame.pack(side=tk.LEFT, padx=30, pady=15, fill=tk.BOTH, expand=True)
        
        # Title
        title_font = tkFont.Font(family="Segoe UI", size=22, weight="bold")
        title_label = tk.Label(left_frame, text="🏨 HOSTEL MANAGEMENT SYSTEM", 
                              font=title_font, bg=self.PRIMARY_COLOR, fg="white")
        title_label.pack(side=tk.LEFT, anchor=tk.W)
        
        # Subtitle
        subtitle_font = tkFont.Font(family="Segoe UI", size=10)
        subtitle_label = tk.Label(left_frame, text="Manage students, rooms, allocations & fees efficiently", 
                                 font=subtitle_font, bg=self.PRIMARY_COLOR, fg="#CBD5E1")
        subtitle_label.pack(side=tk.LEFT, anchor=tk.W, padx=20)
        
        # Right status frame
        right_frame = tk.Frame(header_frame, bg=self.PRIMARY_COLOR)
        right_frame.pack(side=tk.RIGHT, padx=30, pady=15)
        
        status_font = tkFont.Font(family="Segoe UI", size=9)
        status_label = tk.Label(right_frame, text="✓ System Active", 
                               font=status_font, bg=self.PRIMARY_COLOR, fg=self.SUCCESS_COLOR)
        status_label.pack()

    def setup_student_tab(self):
        """Setup Student Management Tab"""
        main_frame = ttk.Frame(self.student_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Input Frame with modern styling
        input_frame = ttk.LabelFrame(main_frame, text="➕ Add New Student", padding=20)
        input_frame.pack(fill=tk.X, padx=0, pady=(0, 15))

        # Create grid with better spacing
        label_font = tkFont.Font(family="Segoe UI", size=10, weight="bold")
        
        tk.Label(input_frame, text="Student ID:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.student_id_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.student_id_entry.grid(row=0, column=1, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Name:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        self.name_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.name_entry.grid(row=0, column=3, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Email:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.email_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.email_entry.grid(row=1, column=1, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Phone:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=1, column=2, sticky=tk.W, padx=10, pady=10)
        self.phone_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.phone_entry.grid(row=1, column=3, padx=10, pady=10, sticky=tk.EW)

        # Configure column weights for better spacing
        for i in range(4):
            input_frame.columnconfigure(i, weight=1)

        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=20, sticky=tk.EW)
        
        ttk.Button(button_frame, text="✅ Add Student", command=self.add_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Clear", command=self.clear_student_form).pack(side=tk.LEFT, padx=5)

        # Delete button with prominent styling - placed before list
        delete_frame = tk.Frame(main_frame, bg=self.BG_COLOR)
        delete_frame.pack(fill=tk.X, padx=0, pady=(10, 15))
        
        delete_btn = tk.Button(delete_frame, text="🗑️  DELETE SELECTED STUDENT", command=self.delete_student,
                               bg=self.ACCENT_COLOR, fg='white', font=('Segoe UI', 10, 'bold'),
                               padx=15, pady=10, relief=tk.RAISED, bd=2, activebackground='#DC2626')
        delete_btn.pack(side=tk.LEFT, padx=5)

        # List Frame
        list_frame = ttk.LabelFrame(main_frame, text="📋 Student List", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Treeview with modern styling
        self.student_tree = ttk.Treeview(list_frame, columns=("ID", "Name", "Email", "Phone", "Room", "Check-in", "Fees"), height=15)
        self.student_tree.column("#0", width=0, stretch=tk.NO)
        self.student_tree.column("ID", anchor=tk.W, width=80)
        self.student_tree.column("Name", anchor=tk.W, width=110)
        self.student_tree.column("Email", anchor=tk.W, width=130)
        self.student_tree.column("Phone", anchor=tk.W, width=90)
        self.student_tree.column("Room", anchor=tk.CENTER, width=60)
        self.student_tree.column("Check-in", anchor=tk.W, width=85)
        self.student_tree.column("Fees", anchor=tk.E, width=80)

        self.student_tree.heading("#0", text="", anchor=tk.W)
        self.student_tree.heading("ID", text="ID", anchor=tk.W)
        self.student_tree.heading("Name", text="Name", anchor=tk.W)
        self.student_tree.heading("Email", text="Email", anchor=tk.W)
        self.student_tree.heading("Phone", text="Phone", anchor=tk.W)
        self.student_tree.heading("Room", text="Room", anchor=tk.CENTER)
        self.student_tree.heading("Check-in", text="Check-in", anchor=tk.W)
        self.student_tree.heading("Fees", text="Fees Paid", anchor=tk.E)

        # Modern row colors
        self.student_tree.tag_configure('oddrow', background='#F8FAFC')
        self.student_tree.tag_configure('evenrow', background='#FFFFFF')

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.student_tree.yview)
        self.student_tree.configure(yscroll=scrollbar.set)
        self.student_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.refresh_student_list()

    def setup_room_tab(self):
        """Setup Room Management Tab"""
        main_frame = ttk.Frame(self.room_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        input_frame = ttk.LabelFrame(main_frame, text="➕ Add New Room", padding=20)
        input_frame.pack(fill=tk.X, padx=0, pady=(0, 15))

        label_font = tkFont.Font(family="Segoe UI", size=10, weight="bold")

        tk.Label(input_frame, text="Room Number:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.room_number_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.room_number_entry.grid(row=0, column=1, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Capacity:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        self.capacity_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.capacity_entry.grid(row=0, column=3, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Room Type:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.room_type_combo = ttk.Combobox(input_frame, width=20, values=["Single", "Double", "Triple"], font=('Segoe UI', 10), state='readonly')
        self.room_type_combo.grid(row=1, column=1, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Rent (Rs):", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=1, column=2, sticky=tk.W, padx=10, pady=10)
        self.rent_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.rent_entry.grid(row=1, column=3, padx=10, pady=10, sticky=tk.EW)

        for i in range(4):
            input_frame.columnconfigure(i, weight=1)

        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=20, sticky=tk.EW)
        
        ttk.Button(button_frame, text="✅ Add Room", command=self.add_room).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Clear", command=self.clear_room_form).pack(side=tk.LEFT, padx=5)

        # Delete button with prominent styling - placed before list
        delete_frame = tk.Frame(main_frame, bg=self.BG_COLOR)
        delete_frame.pack(fill=tk.X, padx=0, pady=(10, 15))
        
        delete_btn = tk.Button(delete_frame, text="🗑️  DELETE SELECTED ROOM", command=self.delete_room,
                               bg=self.ACCENT_COLOR, fg='white', font=('Segoe UI', 10, 'bold'),
                               padx=15, pady=10, relief=tk.RAISED, bd=2, activebackground='#DC2626')
        delete_btn.pack(side=tk.LEFT, padx=5)

        # List Frame
        list_frame = ttk.LabelFrame(main_frame, text="🏠 Room List", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.room_tree = ttk.Treeview(list_frame, columns=("Room", "Type", "Capacity", "Occupants", "Rent"), height=15)
        self.room_tree.column("#0", width=0, stretch=tk.NO)
        self.room_tree.column("Room", anchor=tk.CENTER, width=90)
        self.room_tree.column("Type", anchor=tk.W, width=110)
        self.room_tree.column("Capacity", anchor=tk.CENTER, width=90)
        self.room_tree.column("Occupants", anchor=tk.CENTER, width=110)
        self.room_tree.column("Rent", anchor=tk.E, width=100)

        self.room_tree.heading("#0", text="", anchor=tk.W)
        self.room_tree.heading("Room", text="Room #", anchor=tk.CENTER)
        self.room_tree.heading("Type", text="Type", anchor=tk.W)
        self.room_tree.heading("Capacity", text="Capacity", anchor=tk.CENTER)
        self.room_tree.heading("Occupants", text="Occupancy", anchor=tk.CENTER)
        self.room_tree.heading("Rent", text="Rent (Rs)", anchor=tk.E)

        self.room_tree.tag_configure('full', background='#FEE2E2')
        self.room_tree.tag_configure('available', background='#DCFCE7')

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.room_tree.yview)
        self.room_tree.configure(yscroll=scrollbar.set)
        self.room_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.refresh_room_list()

    def setup_allocation_tab(self):
        """Setup Room Allocation Tab"""
        main_frame = ttk.Frame(self.allocation_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        input_frame = ttk.LabelFrame(main_frame, text="📍 Room Allocation", padding=20)
        input_frame.pack(fill=tk.X, padx=0, pady=(0, 15))

        label_font = tkFont.Font(family="Segoe UI", size=10, weight="bold")

        tk.Label(input_frame, text="Student ID:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.alloc_student_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.alloc_student_entry.grid(row=0, column=1, padx=10, pady=10, sticky=tk.EW)

        tk.Label(input_frame, text="Room Number:", font=label_font, bg=self.CARD_BG, fg=self.PRIMARY_COLOR).grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        self.alloc_room_entry = ttk.Entry(input_frame, width=22, font=('Segoe UI', 10))
        self.alloc_room_entry.grid(row=0, column=3, padx=10, pady=10, sticky=tk.EW)

        for i in range(4):
            input_frame.columnconfigure(i, weight=1)

        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=1, column=0, columnspan=4, pady=20, sticky=tk.EW)
        
        ttk.Button(button_frame, text="✅ Allocate Room", command=self.allocate_room).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Clear", command=self.clear_allocation_form).pack(side=tk.LEFT, padx=5)

        # Deallocate button with prominent styling - placed before list
        deallocate_frame = tk.Frame(main_frame, bg=self.BG_COLOR)
        deallocate_frame.pack(fill=tk.X, padx=0, pady=(10, 15))
        
        deallocate_btn = tk.Button(deallocate_frame, text="❌  DEALLOCATE ROOM", command=self.deallocate_room,
                                   bg=self.ACCENT_COLOR, fg='white', font=('Segoe UI', 10, 'bold'),
                                   padx=15, pady=10, relief=tk.RAISED, bd=2, activebackground='#DC2626')
        deallocate_btn.pack(side=tk.LEFT, padx=5)

        # List Frame
        list_frame = ttk.LabelFrame(main_frame, text="📋 Allocation Details", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.alloc_tree = ttk.Treeview(list_frame, columns=("Room", "Type", "Occupancy", "Students"), height=15)
        self.alloc_tree.column("#0", width=0, stretch=tk.NO)
        self.alloc_tree.column("Room", anchor=tk.CENTER, width=100)
        self.alloc_tree.column("Type", anchor=tk.W, width=110)
        self.alloc_tree.column("Occupancy", anchor=tk.CENTER, width=110)
        self.alloc_tree.column("Students", anchor=tk.W, width=300)

        self.alloc_tree.heading("#0", text="", anchor=tk.W)
        self.alloc_tree.heading("Room", text="Room #", anchor=tk.CENTER)
        self.alloc_tree.heading("Type", text="Type", anchor=tk.W)
        self.alloc_tree.heading("Occupancy", text="Occupancy", anchor=tk.CENTER)
        self.alloc_tree.heading("Students", text="Students", anchor=tk.W)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.alloc_tree.yview)
        self.alloc_tree.configure(yscroll=scrollbar.set)
        self.alloc_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.refresh_allocation_list()

    def setup_monthly_plan_tab(self):
        """Setup Monthly Payment Plan Tab"""
        main_frame = ttk.Frame(self.monthly_plan_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Use grid so the plan area expands and the collect form stays pinned to bottom
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)  # plan_frame will expand

        # Selection Frame
        selection_frame = ttk.Frame(main_frame)
        selection_frame.grid(row=0, column=0, sticky='ew', padx=0, pady=(0, 15))

        ttk.Label(selection_frame, text="Select Student:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        self.monthly_plan_combo = ttk.Combobox(selection_frame, width=40, state='readonly', font=('Segoe UI', 10))
        self.monthly_plan_combo.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.monthly_plan_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_monthly_plan_list())

        # Monthly Plan Frame (expands)
        plan_frame = ttk.LabelFrame(main_frame, text="Monthly Payment Schedule", padding=10)
        plan_frame.grid(row=1, column=0, sticky='nsew', padx=0, pady=(0, 15))
        plan_frame.columnconfigure(0, weight=1)
        plan_frame.rowconfigure(0, weight=1)

        # Create Treeview for monthly payments with Remaining column
        columns = ("Month", "Amount", "Status", "Payment Date", "Remaining")
        self.monthly_plan_tree = ttk.Treeview(plan_frame, columns=columns, height=12)
        self.monthly_plan_tree.column("#0", width=0, stretch=tk.NO)
        self.monthly_plan_tree.column("Month", anchor=tk.W, width=130)
        self.monthly_plan_tree.column("Amount", anchor=tk.E, width=100)
        self.monthly_plan_tree.column("Status", anchor=tk.CENTER, width=140)
        self.monthly_plan_tree.column("Payment Date", anchor=tk.W, width=150)
        self.monthly_plan_tree.column("Remaining", anchor=tk.E, width=100)

        self.monthly_plan_tree.heading("Month", text="Month", anchor=tk.W)
        self.monthly_plan_tree.heading("Amount", text="Amount", anchor=tk.E)
        self.monthly_plan_tree.heading("Status", text="Status", anchor=tk.CENTER)
        self.monthly_plan_tree.heading("Payment Date", text="Payment Date", anchor=tk.W)
        self.monthly_plan_tree.heading("Remaining", text="Remaining", anchor=tk.E)

        # Color coding for payment status
        self.monthly_plan_tree.tag_configure('paid', background='#DCFCE7')      # Green
        self.monthly_plan_tree.tag_configure('due', background='#FEF3C7')        # Yellow
        self.monthly_plan_tree.tag_configure('overdue', background='#FEE2E2')    # Red
        self.monthly_plan_tree.tag_configure('upcoming', background='#EFF6FF')   # Blue

        scrollbar = ttk.Scrollbar(plan_frame, orient=tk.VERTICAL, command=self.monthly_plan_tree.yview)
        self.monthly_plan_tree.configure(yscroll=scrollbar.set)
        self.monthly_plan_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')

        # Payment Summary Frame
        summary_frame = ttk.LabelFrame(main_frame, text="Payment Summary", padding=15)
        summary_frame.grid(row=2, column=0, sticky='ew', padx=0, pady=(0, 15))
        self.summary_text = tk.Text(summary_frame, height=7, font=('Courier', 10),
                       bg=self.CARD_BG, fg=self.FG_COLOR, relief=tk.FLAT)
        self.summary_text.pack(fill=tk.BOTH, expand=True)
        self.summary_text.config(state=tk.DISABLED)

        # Collect Monthly Fee Frame pinned to bottom
        collect_frame = ttk.LabelFrame(main_frame, text="Collect Monthly Fee", padding=15)
        collect_frame.grid(row=3, column=0, sticky='ew', padx=0, pady=0)

        # Input row with proper spacing
        input_row = ttk.Frame(collect_frame)
        input_row.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(input_row, text="Student ID:", font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        self.collect_fee_student = ttk.Entry(input_row, width=20, font=('Segoe UI', 10))
        self.collect_fee_student.pack(side=tk.LEFT, padx=(0, 25))

        ttk.Label(input_row, text="Amount (Rs):", font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        self.collect_fee_amount = ttk.Entry(input_row, width=15, font=('Segoe UI', 10))
        self.collect_fee_amount.pack(side=tk.LEFT, padx=0)

        # Buttons row with good spacing
        button_row = ttk.Frame(collect_frame)
        button_row.pack(fill=tk.X, pady=(6, 6))

        collect_btn = ttk.Button(button_row, text="Collect Fees", command=self.collect_monthly_fee,
                     style='Success.TButton', width=16)
        collect_btn.pack(side=tk.LEFT, padx=10, pady=6)

        clear_btn = ttk.Button(button_row, text="Clear", command=self.clear_collect_fee_form,
                       style='Primary.TButton', width=12)
        clear_btn.pack(side=tk.LEFT, padx=10, pady=6)

        history_btn = ttk.Button(button_row, text="Payment History", command=self.show_payment_history,
                     style='Primary.TButton', width=16)
        history_btn.pack(side=tk.LEFT, padx=10, pady=6)

        # Update combo on initialization
        self.update_monthly_plan_combo()

    def update_monthly_plan_combo(self):
        """Update student combo for monthly plan - show ALL students from database"""
        try:
            if not hasattr(self, 'monthly_plan_combo'):
                return
            
            # Show all students from the system, sorted by ID
            student_ids = [f"{sid} - {self.system.students[sid].name}" for sid in sorted(self.system.students.keys())]
            self.monthly_plan_combo['values'] = student_ids
            if student_ids and not self.monthly_plan_combo.get():
                self.monthly_plan_combo.current(0)
        except Exception as e:
            print(f"Error updating monthly plan combo: {e}")
            traceback.print_exc()

    def refresh_monthly_plan_list(self):
        """Refresh monthly payment plan display"""
        try:
            for item in self.monthly_plan_tree.get_children():
                self.monthly_plan_tree.delete(item)

            selected = self.monthly_plan_combo.get()
            if not selected:
                return

            student_id = selected.split(' - ')[0]
            if student_id not in self.system.students:
                return

            student = self.system.students[student_id]
            
            # If student hasn't checked in, show message
            if not student.check_in_date:
                # Insert a message row
                self.monthly_plan_tree.insert("", "end", values=(
                    "Status: Not Checked In Yet", 
                    "—", 
                    "Please check in student first", 
                    "—",
                    "—"
                ), tags=('upcoming',))
                
                # Update summary
                summary_text = f"Student: {student.name} ({student_id})\nStatus: Not Checked In Yet\nPlease allocate a room and check-in date first."
                self.summary_text.config(state=tk.NORMAL)
                self.summary_text.delete(1.0, tk.END)
                self.summary_text.insert(1.0, summary_text)
                self.summary_text.config(state=tk.DISABLED)
                return

            check_in = datetime.strptime(student.check_in_date, '%Y-%m-%d')
            today = datetime.now()
            monthly_rent = 5000  # Default monthly rent
            
            total_months = 0
            total_due = 0
            months_paid = 0

            # Show 12 months from check-in
            current_date = check_in
            for month_num in range(1, 13):
                total_months += 1
                month_str = current_date.strftime('%B %Y')
                month_key = current_date.strftime('%Y-%m')
                
                # Check if payment is made for this month
                paid = False
                payment_date = ""
                
                if hasattr(student, 'payment_history') and student.payment_history:
                    for payment in student.payment_history:
                        if month_key in payment.get('date', ''):
                            paid = True
                            payment_date = payment.get('date', '')[:10]
                            months_paid += 1
                            break
                
                # Calculate remaining
                remaining = 0 if paid else monthly_rent
                if not paid:
                    total_due += monthly_rent
                
                # Determine status
                if paid:
                    status = "Paid"
                    tag = 'paid'
                elif current_date.month == today.month and current_date.year == today.year:
                    status = "Due This Month"
                    tag = 'due'
                elif current_date < today:
                    status = "Overdue"
                    tag = 'overdue'
                else:
                    status = "Upcoming"
                    tag = 'upcoming'

                self.monthly_plan_tree.insert("", "end", values=(
                    month_str,
                    f"Rs. {monthly_rent}",
                    status,
                    payment_date if payment_date else "Not Paid",
                    f"Rs. {remaining}" if remaining > 0 else "Rs. 0"
                ), tags=(tag,))

                # Move to next month
                if current_date.month == 12:
                    current_date = current_date.replace(year=current_date.year + 1, month=1)
                else:
                    current_date = current_date.replace(month=current_date.month + 1)

            # Update Payment Summary
            total_paid = months_paid * monthly_rent
            summary_text = f"""Student: {student.name} ({student.student_id})
Check-in Date: {student.check_in_date}
Total Months: {total_months}
Total Paid: Rs. {total_paid}
Total Due: Rs. {total_due}
Months Paid: {months_paid}"""
            
            self.summary_text.config(state=tk.NORMAL)
            self.summary_text.delete(1.0, tk.END)
            self.summary_text.insert(1.0, summary_text)
            self.summary_text.config(state=tk.DISABLED)

        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to refresh payment plan: {str(e)}")
            print(f"Error in refresh_monthly_plan_list: {e}")
            traceback.print_exc()


    def export_monthly_plan(self):
        """Export monthly payment plan"""
        try:
            selected = self.monthly_plan_combo.get()
            if not selected:
                messagebox.showerror("⚠️ Error", "Please select a student first!")
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile=f"Monthly_Plan_{selected.split(' - ')[0]}.txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                student_id = selected.split(' - ')[0]
                student = self.system.students[student_id]
                
                content = f"""╔═══════════════════════════════════════════════════════════╗
║         MONTHLY PAYMENT PLAN - {student.name.upper()}
║         Student ID: {student.student_id}
╚═══════════════════════════════════════════════════════════╝

Check-in Date: {student.check_in_date}
Room Number: {student.room_number or 'Not Allocated'}

{'-'*61}
{'Month':<25} {'Amount':<15} {'Status':<20}
{'-'*61}
"""
                
                check_in = datetime.strptime(student.check_in_date, '%Y-%m-%d')
                today = datetime.now()
                current_date = check_in
                
                for month_num in range(1, 13):
                    month_str = current_date.strftime('%B %Y')
                    month_key = current_date.strftime('%Y-%m')
                    
                    paid = False
                    if hasattr(student, 'payment_history') and student.payment_history:
                        for payment in student.payment_history:
                            if month_key in payment.get('date', ''):
                                paid = True
                                break
                    
                    if paid:
                        status = "✓ Paid"
                    elif current_date < today:
                        status = "Overdue"
                    elif current_date.month == today.month and current_date.year == today.year:
                        status = "Due This Month"
                    else:
                        status = "Upcoming"
                    
                    content += f"{month_str:<25} {'Rs. 5000':<15} {status:<20}\n"
                    
                    if current_date.month == 12:
                        current_date = current_date.replace(year=current_date.year + 1, month=1)
                    else:
                        current_date = current_date.replace(month=current_date.month + 1)
                
                content += f"\n{'-'*61}\n"
                content += f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}\n"
                content += f"{'═'*61}\n"
                
                with open(file_path, 'w') as f:
                    f.write(content)
                
                messagebox.showinfo("✅ Success", f"Payment plan exported successfully!\nLocation: {file_path}")
        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to export plan: {str(e)}")
            print(f"Error exporting monthly plan: {e}")
            traceback.print_exc()

    def collect_monthly_fee(self):
        """Collect monthly fees from students"""
        try:
            student_id = self.collect_fee_student.get()
            amount_str = self.collect_fee_amount.get()

            if not student_id or not amount_str:
                messagebox.showerror("⚠️ Error", "Please enter both Student ID and Amount!")
                return

            if student_id not in self.system.students:
                messagebox.showerror("⚠️ Error", "Student ID not found!")
                return

            try:
                amount = float(amount_str)
                if amount <= 0:
                    messagebox.showerror("⚠️ Error", "Amount must be greater than 0!")
                    return
            except ValueError:
                messagebox.showerror("⚠️ Error", "Please enter a valid amount!")
                return

            if self.system.collect_fees(student_id, amount):
                messagebox.showinfo("✅ Success", 
                    f"Fees collected successfully!\n\nStudent: {self.system.students[student_id].name}\nAmount: Rs. {amount}")
                self.clear_collect_fee_form()
                self.update_monthly_plan_combo()
                self.refresh_monthly_plan_list()
                self.update_payment_history_combo()
                self.refresh_payment_history_list()
            else:
                messagebox.showerror("❌ Error", "Failed to collect fees!")
        except Exception as e:
            messagebox.showerror("❌ Error", f"Error collecting fees: {str(e)}")
            print(f"Error in collect_monthly_fee: {e}")
            traceback.print_exc()

    def clear_collect_fee_form(self):
        """Clear the fee collection form"""
        self.collect_fee_student.delete(0, tk.END)
        self.collect_fee_amount.delete(0, tk.END)

    def show_payment_history(self):
        """Show detailed payment history for selected student"""
        try:
            selected = self.monthly_plan_combo.get()
            if not selected:
                messagebox.showerror("⚠️ Error", "Please select a student first!")
                return

            student_id = selected.split(' - ')[0]
            if student_id not in self.system.students:
                messagebox.showerror("⚠️ Error", "Student not found!")
                return

            student = self.system.students[student_id]
            
            # Create payment history window
            history_window = tk.Toplevel(self.root)
            history_window.title(f"Payment History - {student.name}")
            history_window.geometry("600x400")
            history_window.resizable(True, True)

            # Header
            header_frame = tk.Frame(history_window, bg=self.PRIMARY_COLOR, height=60)
            header_frame.pack(fill=tk.X)
            header_frame.pack_propagate(False)

            header_label = tk.Label(header_frame, 
                text=f"Payment History: {student.name} ({student_id})",
                font=('Segoe UI', 12, 'bold'), bg=self.PRIMARY_COLOR, fg='white', pady=10)
            header_label.pack(fill=tk.X)

            # Content frame
            content_frame = ttk.Frame(history_window)
            content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Create treeview for payment history
            columns = ("Date", "Amount", "Description")
            history_tree = ttk.Treeview(content_frame, columns=columns, height=15)
            history_tree.column("#0", width=0, stretch=tk.NO)
            history_tree.column("Date", anchor=tk.W, width=150)
            history_tree.column("Amount", anchor=tk.E, width=120)
            history_tree.column("Description", anchor=tk.W, width=200)

            history_tree.heading("Date", text="Date", anchor=tk.W)
            history_tree.heading("Amount", text="Amount", anchor=tk.E)
            history_tree.heading("Description", text="Description", anchor=tk.W)

            # Add payment history records
            total_paid = 0
            if hasattr(student, 'payment_history') and student.payment_history:
                for payment in student.payment_history:
                    amount = payment.get('amount', 0)
                    date = payment.get('date', 'N/A')
                    desc = payment.get('description', 'Payment')
                    total_paid += amount
                    
                    history_tree.insert("", "end", values=(
                        date,
                        f"Rs. {amount}",
                        desc
                    ))
            else:
                history_tree.insert("", "end", values=(
                    "—", "—", "No payment history"
                ))

            scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=history_tree.yview)
            history_tree.configure(yscroll=scrollbar.set)
            history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            # Footer with total
            footer_frame = ttk.Frame(history_window)
            footer_frame.pack(fill=tk.X, padx=10, pady=10)
            
            ttk.Label(footer_frame, text=f"Total Paid: Rs. {total_paid}", 
                     font=('Segoe UI', 11, 'bold')).pack(side=tk.LEFT)

        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to show payment history: {str(e)}")
            print(f"Error in show_payment_history: {e}")
            traceback.print_exc()

    def setup_payment_history_tab(self):
        """Setup Payment History Tab"""
        main_frame = ttk.Frame(self.payment_history_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Header
        header_label = tk.Label(main_frame, text="💳 Payment History", font=('Segoe UI', 14, 'bold'),
                               bg=self.BG_COLOR, fg=self.PRIMARY_COLOR)
        header_label.pack(anchor=tk.W, pady=(0, 15))

        # Student Selection Frame
        select_frame = ttk.Frame(main_frame)
        select_frame.pack(fill=tk.X, padx=0, pady=(0, 15))

        ttk.Label(select_frame, text="Select Student:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        self.payment_history_combo = ttk.Combobox(select_frame, width=40, state='readonly', font=('Segoe UI', 10))
        self.payment_history_combo.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.payment_history_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_payment_history_list())

        # Payment History Frame
        history_frame = ttk.LabelFrame(main_frame, text="📋 Transaction History", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 15))

        # Create Treeview for payment history
        columns = ("Date", "Amount", "Description", "Running Total")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, height=15)
        self.history_tree.column("#0", width=0, stretch=tk.NO)
        self.history_tree.column("Date", anchor=tk.W, width=180)
        self.history_tree.column("Amount", anchor=tk.E, width=120)
        self.history_tree.column("Description", anchor=tk.W, width=200)
        self.history_tree.column("Running Total", anchor=tk.E, width=130)

        self.history_tree.heading("Date", text="Date", anchor=tk.W)
        self.history_tree.heading("Amount", text="Amount", anchor=tk.E)
        self.history_tree.heading("Description", text="Description", anchor=tk.W)
        self.history_tree.heading("Running Total", text="Running Total", anchor=tk.E)

        self.history_tree.tag_configure('payment', background='#DCFCE7')

        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscroll=scrollbar.set)
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Summary Frame
        summary_frame = ttk.LabelFrame(main_frame, text="Summary", padding=15)
        summary_frame.pack(fill=tk.X, padx=0, pady=0)

        self.history_summary_text = tk.Text(summary_frame, height=5, font=('Courier', 10),
                                           bg=self.CARD_BG, fg=self.FG_COLOR, relief=tk.FLAT)
        self.history_summary_text.pack(fill=tk.BOTH, expand=True)
        self.history_summary_text.config(state=tk.DISABLED)

        # Update combo
        self.update_payment_history_combo()

    def update_payment_history_combo(self):
        """Update student combo for payment history - show ALL students from database"""
        try:
            if not hasattr(self, 'payment_history_combo'):
                return
            
            # Show all students from the system, not just those with payment history
            students = [f"{student_id} - {self.system.students[student_id].name}" 
                       for student_id in sorted(self.system.students.keys())]
            
            self.payment_history_combo['values'] = students
            if students and not self.payment_history_combo.get():
                self.payment_history_combo.current(0)
                self.refresh_payment_history_list()
        except Exception as e:
            print(f"Error updating payment history combo: {e}")
            traceback.print_exc()

    def refresh_payment_history_list(self):
        """Refresh payment history display"""
        try:
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)

            selected = self.payment_history_combo.get()
            if not selected:
                return

            student_id = selected.split(' - ')[0]
            if student_id not in self.system.students:
                return

            student = self.system.students[student_id]
            
            # Display payment history
            running_total = 0
            if hasattr(student, 'payment_history') and student.payment_history:
                for payment in student.payment_history:
                    amount = payment.get('amount', 0)
                    running_total += amount
                    date = payment.get('date', 'N/A')
                    desc = payment.get('description', 'Payment')
                    
                    self.history_tree.insert("", "end", values=(
                        date,
                        f"Rs. {amount}",
                        desc,
                        f"Rs. {running_total}"
                    ), tags=('payment',))
            else:
                self.history_tree.insert("", "end", values=(
                    "—", "—", "No transaction history", "—"
                ))

            # Update summary
            total_paid = student.fees_paid
            summary = f"Student: {student.name} ({student_id})\n"
            summary += f"Total Payments: {len(student.payment_history) if hasattr(student, 'payment_history') else 0}\n"
            summary += f"Total Amount Paid: Rs. {total_paid}"
            
            self.history_summary_text.config(state=tk.NORMAL)
            self.history_summary_text.delete(1.0, tk.END)
            self.history_summary_text.insert(1.0, summary)
            self.history_summary_text.config(state=tk.DISABLED)

        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to refresh payment history: {str(e)}")
            print(f"Error in refresh_payment_history_list: {e}")
            traceback.print_exc()

    def setup_receipt_tab(self):
        """Setup Payment Receipts Tab"""
        main_frame = ttk.Frame(self.receipt_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Header
        header_label = tk.Label(main_frame, text="💳 Payment Receipts", font=('Segoe UI', 14, 'bold'),
                               bg=self.BG_COLOR, fg=self.PRIMARY_COLOR)
        header_label.pack(anchor=tk.W, pady=(0, 15))

        # List Frame
        list_frame = ttk.LabelFrame(main_frame, text="📋 Student Payment Records", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.receipt_tree = ttk.Treeview(list_frame, columns=("ID", "Name", "Room", "Amount", "Date", "Status"), height=20)
        self.receipt_tree.column("#0", width=0, stretch=tk.NO)
        self.receipt_tree.column("ID", anchor=tk.W, width=110)
        self.receipt_tree.column("Name", anchor=tk.W, width=140)
        self.receipt_tree.column("Room", anchor=tk.CENTER, width=70)
        self.receipt_tree.column("Amount", anchor=tk.E, width=110)
        self.receipt_tree.column("Date", anchor=tk.W, width=100)
        self.receipt_tree.column("Status", anchor=tk.CENTER, width=100)

        self.receipt_tree.heading("#0", text="", anchor=tk.W)
        self.receipt_tree.heading("ID", text="Student ID", anchor=tk.W)
        self.receipt_tree.heading("Name", text="Name", anchor=tk.W)
        self.receipt_tree.heading("Room", text="Room", anchor=tk.CENTER)
        self.receipt_tree.heading("Amount", text="Amount Paid (Rs)", anchor=tk.E)
        self.receipt_tree.heading("Date", text="Date", anchor=tk.W)
        self.receipt_tree.heading("Status", text="Status", anchor=tk.CENTER)

        self.receipt_tree.tag_configure('paid', background='#DCFCE7')
        self.receipt_tree.tag_configure('partial', background='#FEF3C7')
        self.receipt_tree.tag_configure('pending', background='#FEE2E2')

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.receipt_tree.yview)
        self.receipt_tree.configure(yscroll=scrollbar.set)
        self.receipt_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, padx=0, pady=15)

        ttk.Button(button_frame, text="🖨️ Print Receipt", command=self.print_receipt).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Download Receipt", command=self.download_receipt).pack(side=tk.LEFT, padx=5)

        self.refresh_receipt_list()

    def refresh_receipt_list(self):
        """Refresh payment receipt list"""
        for item in self.receipt_tree.get_children():
            self.receipt_tree.delete(item)

        for student in sorted(self.system.students.values(), key=lambda x: x.student_id):
            if student.fees_paid > 0:  # Only show students who have paid
                status = "✓ Paid"
                tag = 'paid'
                
                self.receipt_tree.insert("", "end", values=(
                    student.student_id,
                    student.name,
                    student.room_number or "—",
                    f"Rs. {student.fees_paid:.2f}",
                    student.check_in_date or "—",
                    status
                ), tags=(tag,))

    def print_receipt(self):
        """Print selected receipt"""
        selected = self.receipt_tree.selection()
        if not selected:
            messagebox.showerror("⚠️ Error", "Please select a student to print receipt!")
            return
        
        values = self.receipt_tree.item(selected)["values"]
        student_id = values[0]
        student = self.system.students.get(student_id)
        
        if student and student.fees_paid > 0:
            receipt_text = f"""
╔════════════════════════════════════════╗
║      HOSTEL MANAGEMENT SYSTEM          ║
║        PAYMENT RECEIPT                 ║
╚════════════════════════════════════════╝

Receipt Details:
─────────────────────────────────────────
Student ID         : {student.student_id}
Student Name       : {student.name}
Email              : {student.email}
Phone              : {student.phone}
Room Number        : {student.room_number or 'Not Allocated'}
Check-in Date      : {student.check_in_date or 'Not Checked-in'}

Payment Information:
─────────────────────────────────────────
Amount Paid        : Rs. {student.fees_paid:.2f}
Date Paid          : {datetime.now().strftime('%Y-%m-%d')}
Status             : ✓ Payment Received

─────────────────────────────────────────
Generated on: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}

Thank you for your payment!
═════════════════════════════════════════
"""
            messagebox.showinfo("💳 Receipt", receipt_text)

    def download_receipt(self):
        """Download receipt as text file"""
        selected = self.receipt_tree.selection()
        if not selected:
            messagebox.showerror("⚠️ Error", "Please select a student to download receipt!")
            return
        
        values = self.receipt_tree.item(selected)["values"]
        student_id = values[0]
        student = self.system.students.get(student_id)
        
        if student and student.fees_paid > 0:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile=f"Receipt_{student_id}.txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                try:
                    receipt_text = f"""╔════════════════════════════════════════╗
║      HOSTEL MANAGEMENT SYSTEM          ║
║        PAYMENT RECEIPT                 ║
╚════════════════════════════════════════╝

Receipt Details:
─────────────────────────────────────────
Student ID         : {student.student_id}
Student Name       : {student.name}
Email              : {student.email}
Phone              : {student.phone}
Room Number        : {student.room_number or 'Not Allocated'}
Check-in Date      : {student.check_in_date or 'Not Checked-in'}

Payment Information:
─────────────────────────────────────────
Amount Paid        : Rs. {student.fees_paid:.2f}
Date Paid          : {datetime.now().strftime('%Y-%m-%d')}
Status             : ✓ Payment Received

─────────────────────────────────────────
Generated on: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}

Thank you for your payment!
═════════════════════════════════════════
"""
                    with open(file_path, 'w') as f:
                        f.write(receipt_text)
                    messagebox.showinfo("✅ Success", f"Receipt downloaded successfully!\nLocation: {file_path}")
                except Exception as e:
                    messagebox.showerror("❌ Error", f"Failed to download receipt: {str(e)}")

    def setup_report_tab(self):
        """Setup Report Tab"""
        main_frame = ttk.Frame(self.report_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Stats frame with modern card design
        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(fill=tk.X, padx=0, pady=(0, 20))
        
        self.stat_labels = {}
        stats = [
            ("👥 Students", "0"),
            ("🏠 Rooms", "0"),
            ("📊 Occupancy", "0%"),
            ("💰 Total Fees", "Rs. 0")
        ]
        
        for i, (label, value) in enumerate(stats):
            # Modern card style
            stat_box = tk.Frame(stats_frame, bg=self.CARD_BG, relief=tk.FLAT, bd=1)
            stat_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Add colored top border based on stat type
            colors = [self.SECONDARY_COLOR, self.SUCCESS_COLOR, self.WARNING_COLOR, self.ACCENT_COLOR]
            border_frame = tk.Frame(stat_box, bg=colors[i], height=4)
            border_frame.pack(fill=tk.X, side=tk.TOP)
            
            label_font = tkFont.Font(family="Segoe UI", size=9, weight="bold")
            value_font = tkFont.Font(family="Segoe UI", size=18, weight="bold")
            
            tk.Label(stat_box, text=label, font=label_font, bg=self.CARD_BG, 
                    fg=self.PRIMARY_COLOR).pack(pady=(15, 5), padx=10)
            self.stat_labels[label] = tk.Label(stat_box, text=value, font=value_font, 
                                              bg=self.CARD_BG, fg=colors[i])
            self.stat_labels[label].pack(pady=(0, 15), padx=10)
        
        # Report frame with improved styling
        report_label = tk.Label(main_frame, text="📊 Detailed Report", font=('Segoe UI', 12, 'bold'),
                               bg=self.BG_COLOR, fg=self.PRIMARY_COLOR)
        report_label.pack(anchor=tk.W, pady=(15, 8))
        
        report_frame = tk.Frame(main_frame, bg=self.CARD_BG, relief=tk.FLAT, bd=1, highlightthickness=1, highlightbackground=self.BORDER_COLOR)
        report_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.report_text = tk.Text(report_frame, height=20, width=90, font=("Courier New", 9), 
                                   bg=self.CARD_BG, fg=self.FG_COLOR, relief=tk.FLAT, bd=0, 
                                   padx=15, pady=15, wrap=tk.WORD)
        self.report_text.pack(fill=tk.BOTH, expand=True)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, padx=0, pady=15)

        ttk.Button(button_frame, text="🔄 Refresh Report", command=self.generate_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Export Report", command=self.export_report).pack(side=tk.LEFT, padx=5)

        self.generate_report()

    def add_student(self):
        student_id = self.student_id_entry.get().strip()
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not all([student_id, name, email, phone]):
            messagebox.showerror("⚠️  Validation Error", "All fields are required!")
            return

        if self.system.add_student(student_id, name, email, phone):
            messagebox.showinfo("✅ Success", "Student added successfully!")
            self.clear_student_form()
            self.refresh_student_list()
        else:
            messagebox.showerror("❌ Error", "Student already exists!")

    def clear_student_form(self):
        self.student_id_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)

    def add_room(self):
        try:
            room_number = int(self.room_number_entry.get().strip())
            capacity = int(self.capacity_entry.get().strip())
            room_type = self.room_type_combo.get().strip()
            rent = float(self.rent_entry.get().strip())

            if not room_type:
                messagebox.showerror("⚠️  Validation Error", "Please select room type!")
                return

            if self.system.add_room(room_number, capacity, room_type, rent):
                messagebox.showinfo("✅ Success", "Room added successfully!")
                self.clear_room_form()
                self.refresh_room_list()
                self.refresh_allocation_list()
            else:
                messagebox.showerror("❌ Error", "Room already exists!")
        except ValueError:
            messagebox.showerror("⚠️  Validation Error", "Please enter valid numbers!")

    def clear_room_form(self):
        self.room_number_entry.delete(0, tk.END)
        self.capacity_entry.delete(0, tk.END)
        self.room_type_combo.set("")
        self.rent_entry.delete(0, tk.END)

    def allocate_room(self):
        student_id = self.alloc_student_entry.get().strip()
        try:
            room_number = int(self.alloc_room_entry.get().strip())
        except ValueError:
            messagebox.showerror("⚠️  Validation Error", "Please enter valid inputs!")
            return

        if self.system.allocate_room(student_id, room_number):
            messagebox.showinfo("✅ Success", "Room allocated successfully!")
            self.clear_allocation_form()
            self.refresh_student_list()
            self.refresh_allocation_list()
            self.refresh_fees_list()
            self.generate_report()
        else:
            messagebox.showerror("❌ Error", "Failed to allocate room! Check if student/room exists or room is full!")

    def clear_allocation_form(self):
        self.alloc_student_entry.delete(0, tk.END)
        self.alloc_room_entry.delete(0, tk.END)

    def deallocate_room(self):
        student_id = self.alloc_student_entry.get().strip()

        if self.system.deallocate_room(student_id):
            messagebox.showinfo("✅ Success", "Room deallocated successfully!")
            self.clear_allocation_form()
            self.refresh_student_list()
            self.refresh_allocation_list()
            self.refresh_fees_list()
            self.generate_report()
        else:
            messagebox.showerror("❌ Error", "Failed to deallocate room!")

    def collect_fees(self):
        student_id = self.fees_student_entry.get().strip()
        try:
            amount = float(self.fees_amount_entry.get().strip())
        except ValueError:
            messagebox.showerror("⚠️  Validation Error", "Please enter a valid amount!")
            return

        if self.system.collect_fees(student_id, amount):
            messagebox.showinfo("✅ Success", f"Fees of Rs. {amount} collected successfully!")
            self.clear_fees_form()
            self.refresh_fees_list()
            self.refresh_student_list()
            self.refresh_receipt_list()
            self.update_monthly_plan_combo()
            if hasattr(self, 'monthly_plan_tree'):
                self.refresh_monthly_plan_list()
            self.generate_report()
        else:
            messagebox.showerror("❌ Error", "Student not found!")

    def clear_fees_form(self):
        self.fees_student_entry.delete(0, tk.END)
        self.fees_amount_entry.delete(0, tk.END)

    def delete_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showerror("⚠️  Error", "Please select a student!")
            return

        student_id = self.student_tree.item(selected)["values"][0]
        if messagebox.askyesno("🗑️  Confirm Delete", f"Delete student {student_id}?"):
            if self.system.delete_student(student_id):
                messagebox.showinfo("✅ Success", "Student deleted successfully!")
                self.refresh_student_list()
                self.refresh_allocation_list()
                self.refresh_fees_list()
                self.refresh_receipt_list()
                self.generate_report()
            else:
                messagebox.showerror("❌ Error", "Failed to delete student!")

    def delete_room(self):
        selected = self.room_tree.selection()
        if not selected:
            messagebox.showerror("⚠️  Error", "Please select a room!")
            return

        room_number = int(self.room_tree.item(selected)["values"][0])
        if messagebox.askyesno("🗑️  Confirm Delete", f"Delete room {room_number}?"):
            if self.system.delete_room(room_number):
                messagebox.showinfo("✅ Success", "Room deleted successfully!")
                self.refresh_room_list()
                self.refresh_allocation_list()
                self.generate_report()
            else:
                messagebox.showerror("❌ Error", "Room has occupants! Cannot delete!")

    def refresh_student_list(self):
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)

        toggle = False
        for student in self.system.students.values():
            tag = 'evenrow' if toggle else 'oddrow'
            toggle = not toggle
            self.student_tree.insert("", "end", values=(
                student.student_id,
                student.name,
                student.email,
                student.phone,
                student.room_number or "—",
                student.check_in_date or "—",
                f"Rs. {student.fees_paid:.2f}"
            ), tags=(tag,))

    def refresh_room_list(self):
        for item in self.room_tree.get_children():
            self.room_tree.delete(item)

        for room in sorted(self.system.rooms.values(), key=lambda x: x.room_number):
            occupancy = f"{len(room.occupants)}/{room.capacity}"
            is_full = len(room.occupants) >= room.capacity
            tag = 'full' if is_full else 'available'
            
            self.room_tree.insert("", "end", values=(
                room.room_number,
                room.room_type,
                room.capacity,
                occupancy,
                f"Rs. {room.rent:.2f}"
            ), tags=(tag,))

    def refresh_allocation_list(self):
        for item in self.alloc_tree.get_children():
            self.alloc_tree.delete(item)

        for room in sorted(self.system.rooms.values(), key=lambda x: x.room_number):
            occupancy = f"{len(room.occupants)}/{room.capacity}"
            students = ", ".join(room.occupants) if room.occupants else "Empty"
            self.alloc_tree.insert("", "end", values=(
                room.room_number,
                room.room_type,
                occupancy,
                students
            ))

    def refresh_fees_list(self):
        for item in self.fees_tree.get_children():
            self.fees_tree.delete(item)

        for student in self.system.students.values():
            tag = 'paid' if student.fees_paid > 0 else 'pending'
            self.fees_tree.insert("", "end", values=(
                student.student_id,
                student.name,
                student.room_number or "—",
                f"Rs. {student.fees_paid:.2f}"
            ), tags=(tag,))

    def generate_report(self):
        self.report_text.delete(1.0, tk.END)

        total_students = len(self.system.students)
        total_rooms = len(self.system.rooms)
        occupied_beds = sum(len(room.occupants) for room in self.system.rooms.values())
        total_capacity = sum(room.capacity for room in self.system.rooms.values())
        total_fees = sum(student.fees_paid for student in self.system.students.values())

        # Calculate occupancy rate BEFORE using it
        if total_capacity > 0:
            occupancy_rate = (occupied_beds / total_capacity * 100)
        else:
            occupancy_rate = 0.0

        # Calculate average fees BEFORE using it
        if total_students > 0:
            avg_fees = (total_fees / total_students)
        else:
            avg_fees = 0.0

        # Update stat labels with new keys
        self.stat_labels["👥 Students"].config(text=str(total_students))
        self.stat_labels["🏠 Rooms"].config(text=str(total_rooms))
        self.stat_labels["📊 Occupancy"].config(text=f"{occupancy_rate:.1f}%")
        self.stat_labels["💰 Total Fees"].config(text=f"Rs. {total_fees:.2f}")

        # Now use the pre-calculated values
        report = f"""
╔════════════════════════════════════════════════════════════════════════════════╗
║                  🏨 HOSTEL MANAGEMENT SYSTEM - DETAILED REPORT                 ║
╚════════════════════════════════════════════════════════════════════════════════╝

📊 SUMMARY STATISTICS
───────────────────────────────────────────────────────────────────────────────
  Total Students              : {total_students:>3}
  Total Rooms                 : {total_rooms:>3}
  Total Bed Capacity          : {total_capacity:>3}
  Occupied Beds               : {occupied_beds:>3}
  Available Beds              : {total_capacity - occupied_beds:>3}
  Occupancy Rate              : {occupancy_rate:>6.2f}%

💰 FINANCIAL SUMMARY
───────────────────────────────────────────────────────────────────────────────
  Total Fees Collected        : Rs. {total_fees:>12.2f}
  Average Fees per Student    : Rs. {avg_fees:>12.2f}
  Outstanding Fees            : Rs. {(total_students * 5000 - total_fees):>12.2f}

🏠 DETAILED ROOM INFORMATION
───────────────────────────────────────────────────────────────────────────────
"""
        for room in sorted(self.system.rooms.values(), key=lambda x: x.room_number):
            occupancy = f"{len(room.occupants)}/{room.capacity}"
            occupancy_pct = (len(room.occupants) / room.capacity * 100) if room.capacity > 0 else 0
            status = "🔴 FULL" if len(room.occupants) >= room.capacity else "🟢 AVAILABLE"
            
            report += f"\n  Room {room.room_number:>3} ({room.room_type} Room) [{status}]\n"
            report += f"  ├─ Occupancy Status    : {occupancy} ({occupancy_pct:.0f}%)\n"
            report += f"  ├─ Monthly Rent        : Rs. {room.rent:>10.2f}\n"
            report += f"  ├─ Total Monthly Income: Rs. {room.rent * len(room.occupants):>10.2f}\n"
            if room.occupants:
                report += f"  └─ Residents          : {', '.join(room.occupants)}\n"
            else:
                report += f"  └─ Status             : VACANT\n"

        # Student Details
        report += f"\n👥 STUDENT DETAILS\n"
        report += f"───────────────────────────────────────────────────────────────────────────────\n"
        
        if self.system.students:
            report += f"{'ID':<15} {'Name':<20} {'Room':<6} {'Fees Paid':<15} {'Status':<12}\n"
            report += f"───────────────────────────────────────────────────────────────────────────────\n"
            for student in sorted(self.system.students.values(), key=lambda x: x.student_id):
                fees_status = "✓ Paid" if student.fees_paid > 0 else "✗ Pending"
                report += f"{student.student_id:<15} {student.name:<20} {str(student.room_number or '-'):<6} Rs. {student.fees_paid:>10.2f}  {fees_status:<12}\n"
        else:
            report += "  No students registered yet.\n"

        report += f"\n{'═'*80}\n"
        report += f"Report Generated: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}\n"
        report += f"{'═'*80}\n"

        self.report_text.insert(1.0, report)
        
        # Configure tags for better styling
        self.report_text.tag_config("title", font=("Courier", 11, "bold"), foreground="#0EA5E9")
        self.report_text.tag_config("section", font=("Courier", 10, "bold"), foreground="#10B981")
        self.report_text.tag_config("data", font=("Courier", 9))

# ...existing code...

    def export_report(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    f.write(self.report_text.get(1.0, tk.END))
                messagebox.showinfo("✅ Export Successful", f"Report exported to {file_path}")
            except Exception as e:
                messagebox.showerror("❌ Export Failed", f"Error: {str(e)}")


def main():
    root = tk.Tk()
    app = HostelManagementGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()