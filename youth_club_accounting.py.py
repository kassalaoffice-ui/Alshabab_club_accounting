import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

class YouthClubAccountingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("نظام حسابات نادي الشباب للتربية البدنية")
        self.root.geometry("1100x700")
        self.root.resizable(True, True)
        
        # إنشاء قاعدة البيانات
        self.init_database()
        
        # إنشاء واجهة المستخدم
        self.create_login_screen()
    
    def init_database(self):
        """إنشاء قاعدة البيانات والجداول"""
        try:
            self.conn = sqlite3.connect('youth_club.db')
            self.cursor = self.conn.cursor()
            
            # جدول الأصول الثابتة
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_type TEXT NOT NULL,
                    asset_name TEXT NOT NULL,
                    description TEXT,
                    location TEXT,
                    purchase_date TEXT,
                    original_value REAL DEFAULT 0,
                    useful_life INTEGER,
                    status TEXT DEFAULT 'جيد',
                    notes TEXT
                )
            ''')
            
            # جدول حقوق اللاعبين
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    position TEXT,
                    contract_value REAL DEFAULT 0,
                    paid_amount REAL DEFAULT 0,
                    remaining_amount REAL DEFAULT 0,
                    contract_date TEXT,
                    status TEXT DEFAULT 'نشط'
                )
            ''')
            
            # جدول اليومية
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS journal_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    description TEXT NOT NULL,
                    debit_account TEXT NOT NULL,
                    credit_account TEXT NOT NULL,
                    amount REAL NOT NULL,
                    reference TEXT,
                    entry_type TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # جدول الإيجارات
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS rentals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_name TEXT NOT NULL,
                    property_type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    rental_period TEXT,
                    payment_date TEXT NOT NULL,
                    status TEXT DEFAULT 'مدفوع'
                )
            ''')
            
            # جدول المستخدمين
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT DEFAULT 'محاسب'
                )
            ''')
            
            # إضافة مستخدم افتراضي (إذا لم يكن موجوداً)
            try:
                self.cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                                  ('admin', 'admin123', 'مدير'))
                self.conn.commit()
            except sqlite3.IntegrityError:
                pass  # المستخدم موجود مسبقاً
                
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل إنشاء قاعدة البيانات: {str(e)}")
    
    def create_login_screen(self):
        """إنشاء شاشة تسجيل الدخول"""
        # تنظيف النافذة
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # الشعار والعنوان
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=10, pady=30)
        
        ttk.Label(header_frame, text="نادي الشباب للتربية البدنية", 
                 font=("Arial", 24, "bold"), foreground="#2c3e50").pack()
        ttk.Label(header_frame, text="النظام المحاسبي المتكامل", 
                 font=("Arial", 14), foreground="#3498db").pack(pady=(5, 0))
        
        # إطار تسجيل الدخول
        login_frame = ttk.Frame(self.root, padding=30, relief=tk.RAISED, borderwidth=2)
        login_frame.pack(expand=True)
        
        # اسم المستخدم
        ttk.Label(login_frame, text="اسم المستخدم:", font=("Arial", 12)).grid(row=0, column=0, pady=15, padx=15, sticky=tk.E)
        self.username_entry = ttk.Entry(login_frame, font=("Arial", 12), width=30)
        self.username_entry.grid(row=0, column=1, pady=15, padx=15)
        self.username_entry.insert(0, "admin")
        
        # كلمة المرور
        ttk.Label(login_frame, text="كلمة المرور:", font=("Arial", 12)).grid(row=1, column=0, pady=15, padx=15, sticky=tk.E)
        self.password_entry = ttk.Entry(login_frame, font=("Arial", 12), width=30, show="*")
        self.password_entry.grid(row=1, column=1, pady=15, padx=15)
        self.password_entry.insert(0, "admin123")
        self.password_entry.bind('<Return>', lambda event: self.login())
        
        # زر الدخول
        login_btn = ttk.Button(login_frame, text="تسجيل الدخول", 
                              command=self.login, width=25)
        login_btn.grid(row=2, column=0, columnspan=2, pady=30)
        
        # ربط زر الدخول بالضغط على Enter
        self.root.bind('<Return>', lambda event: self.login())
    
    def login(self):
        """وظيفة تسجيل الدخول"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("خطأ", "يرجى إدخال اسم المستخدم وكلمة المرور")
            return
        
        try:
            self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user = self.cursor.fetchone()
            
            if user:
                messagebox.showinfo("نجاح", f"مرحباً {username}!")
                self.show_main_dashboard()
            else:
                messagebox.showerror("خطأ", "بيانات الدخول غير صحيحة")
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل عملية الدخول: {str(e)}")
    
    def show_main_dashboard(self):
        """عرض لوحة التحكم الرئيسية"""
        # تنظيف النافذة
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # شريط التنقل الجانبي
        sidebar = ttk.Frame(self.root, width=220, relief=tk.RAISED, borderwidth=1)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        
        ttk.Label(sidebar, text="القائمة الرئيسية", font=("Arial", 14, "bold"), 
                 padding=15).pack(pady=10)
        
        menu_items = [
            ("🏠 لوحة التحكم", self.show_dashboard),
            ("🏢 الأصول الثابتة", self.view_assets),
            ("⚽ حقوق اللاعبين", self.view_player_debts),
            ("📝 اليومية", self.view_journal),
            ("💰 الإيجارات", self.rental_report),
            ("📊 ميزان المراجعة", self.trial_balance),
            ("📈 قائمة الدخل", self.income_statement),
            ("💼 الميزانية", self.balance_sheet),
            ("🚪 تسجيل خروج", self.create_login_screen)
        ]
        
        for text, command in menu_items:
            btn = ttk.Button(sidebar, text=text, command=command, width=22)
            btn.pack(pady=5, padx=10)
        
        # المنطقة الرئيسية - عرض لوحة التحكم افتراضياً
        self.main_area = ttk.Frame(self.root)
        self.main_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.show_dashboard()
    
    def show_dashboard(self):
        """عرض لوحة التحكم الرئيسية"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # رأس الصفحة
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=25)
        
        ttk.Label(header, text="لوحة التحكم", font=("Arial", 22, "bold"), 
                 foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text=f"تاريخ اليوم: {datetime.now().strftime('%d %B %Y')}", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # بطاقات ملخص الأداء
        summary_frame = ttk.Frame(self.main_area)
        summary_frame.pack(fill=tk.X, padx=30, pady=10)
        
        cards_data = [
            ("إجمالي الأصول", "5.12 مليار ج.س", "#3498db"),
            ("السيولة", "57.2 مليون ج.س", "#2ecc71"),
            ("الالتزامات", "24.5 مليون ج.س", "#e74c3c"),
            ("صافي الخسارة", "16.8 مليون ج.س", "#9b59b6")
        ]
        
        for i, (title, value, color) in enumerate(cards_data):
            card = ttk.Frame(summary_frame, relief=tk.RAISED, borderwidth=1)
            card.grid(row=0, column=i, padx=12, pady=10, sticky="nsew")
            summary_frame.columnconfigure(i, weight=1)
            
            ttk.Label(card, text=title, font=("Arial", 11, "bold"), 
                     foreground="#7f8c8d").pack(pady=(15, 5))
            ttk.Label(card, text=value, font=("Arial", 14, "bold"), 
                     foreground=color).pack(pady=(5, 15))
        
        # إحصائيات سريعة
        stats_frame = ttk.LabelFrame(self.main_area, text="إحصائيات النشاط", padding=15)
        stats_frame.pack(fill=tk.X, padx=30, pady=20)
        
        stats = [
            ("إيرادات الفترة", "13,965,000 ج.س", "#27ae60"),
            ("المصروفات", "30,752,500 ج.س", "#c0392b"),
            ("عدد اللاعبين", "24 لاعب", "#2980b9"),
            ("الأصول المسجلة", "65 أصل", "#8e44ad")
        ]
        
        for i, (label, value, color) in enumerate(stats):
            frame = ttk.Frame(stats_frame)
            frame.grid(row=0, column=i, padx=15, pady=10)
            ttk.Label(frame, text=label, font=("Arial", 10), foreground="#7f8c8d").pack()
            ttk.Label(frame, text=value, font=("Arial", 12, "bold"), foreground=color).pack(pady=(5, 0))
    
    # وظائف إدارة الأصول
    def add_asset(self):
        """إضافة أصل جديد"""
        asset_window = tk.Toplevel(self.root)
        asset_window.title("إضافة أصل جديد")
        asset_window.geometry("600x550")
        asset_window.resizable(False, False)
        
        # إطارات الإدخال
        main_frame = ttk.Frame(asset_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # نوع الأصل
        ttk.Label(main_frame, text="نوع الأصل:", font=("Arial", 11)).grid(row=0, column=0, sticky=tk.W, pady=8)
        asset_type_combo = ttk.Combobox(main_frame, width=35, state="readonly", font=("Arial", 10))
        asset_type_combo['values'] = [
            "أراضي", "مباني ومنشآت", "وسائل نقل", "أثاث ومكاتب", 
            "تجهيزات رياضية", "أجهزة ومعدات", "أصول غير ملموسة"
        ]
        asset_type_combo.set("أراضي")
        asset_type_combo.grid(row=0, column=1, pady=8, padx=10)
        
        # اسم الأصل
        ttk.Label(main_frame, text="اسم الأصل:", font=("Arial", 11)).grid(row=1, column=0, sticky=tk.W, pady=8)
        asset_name_entry = ttk.Entry(main_frame, width=38, font=("Arial", 10))
        asset_name_entry.grid(row=1, column=1, pady=8, padx=10)
        
        # الوصف
        ttk.Label(main_frame, text="الوصف:", font=("Arial", 11)).grid(row=2, column=0, sticky=tk.W, pady=8)
        description_entry = tk.Text(main_frame, height=3, width=38, font=("Arial", 10))
        description_entry.grid(row=2, column=1, pady=8, padx=10)
        
        # الموقع
        ttk.Label(main_frame, text="الموقع:", font=("Arial", 11)).grid(row=3, column=0, sticky=tk.W, pady=8)
        location_entry = ttk.Entry(main_frame, width=38, font=("Arial", 10))
        location_entry.grid(row=3, column=1, pady=8, padx=10)
        
        # تاريخ الشراء
        ttk.Label(main_frame, text="تاريخ الشراء:", font=("Arial", 11)).grid(row=4, column=0, sticky=tk.W, pady=8)
        purchase_date_entry = ttk.Entry(main_frame, width=38, font=("Arial", 10))
        purchase_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        purchase_date_entry.grid(row=4, column=1, pady=8, padx=10)
        
        # القيمة الأصلية
        ttk.Label(main_frame, text="القيمة الأصلية (ج.س):", font=("Arial", 11)).grid(row=5, column=0, sticky=tk.W, pady=8)
        value_entry = ttk.Entry(main_frame, width=38, font=("Arial", 10))
        value_entry.grid(row=5, column=1, pady=8, padx=10)
        
        # العمر الافتراضي
        ttk.Label(main_frame, text="العمر الافتراضي (سنة):", font=("Arial", 11)).grid(row=6, column=0, sticky=tk.W, pady=8)
        life_entry = ttk.Entry(main_frame, width=38, font=("Arial", 10))
        life_entry.grid(row=6, column=1, pady=8, padx=10)
        
        # الحالة
        ttk.Label(main_frame, text="الحالة:", font=("Arial", 11)).grid(row=7, column=0, sticky=tk.W, pady=8)
        status_combo = ttk.Combobox(main_frame, width=35, state="readonly", font=("Arial", 10))
        status_combo['values'] = ["جيد", "متوسط", "سيء"]
        status_combo.set("جيد")
        status_combo.grid(row=7, column=1, pady=8, padx=10)
        
        def save_asset():
            try:
                asset_type = asset_type_combo.get()
                asset_name = asset_name_entry.get().strip()
                description = description_entry.get("1.0", tk.END).strip()
                location = location_entry.get().strip()
                purchase_date = purchase_date_entry.get().strip()
                original_value = float(value_entry.get() or 0)
                useful_life = int(life_entry.get() or 0)
                status = status_combo.get()
                
                if not asset_name:
                    messagebox.showerror("خطأ", "يرجى إدخال اسم الأصل")
                    return
                
                self.cursor.execute('''
                    INSERT INTO assets (asset_type, asset_name, description, location, 
                                      purchase_date, original_value, useful_life, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (asset_type, asset_name, description, location, purchase_date, 
                      original_value, useful_life, status))
                self.conn.commit()
                
                messagebox.showinfo("نجاح", "تم إضافة الأصل بنجاح")
                asset_window.destroy()
                self.view_assets()  # تحديث قائمة الأصول
                
            except ValueError:
                messagebox.showerror("خطأ", "يرجى إدخال قيم رقمية صحيحة للقيمة والعمر الافتراضي")
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل الحفظ: {str(e)}")
        
        # أزرار الحفظ والإلغاء
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=25)
        
        ttk.Button(btn_frame, text="حفظ", command=save_asset, 
                  width=12).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="إلغاء", command=asset_window.destroy, 
                  width=12).pack(side=tk.LEFT, padx=10)
    
    def view_assets(self):
        """عرض قائمة الأصول"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="قائمة الأصول الثابتة", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text="نادي الشباب للتربية البدنية", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # زر الإضافة
        btn_frame = ttk.Frame(self.main_area)
        btn_frame.pack(fill=tk.X, padx=30, pady=(0, 15))
        
        ttk.Button(btn_frame, text="إضافة أصل جديد", 
                  command=self.add_asset, width=20).pack(side=tk.LEFT)
        
        # جدول الأصول
        columns = ("id", "type", "name", "value", "location", "status")
        tree = ttk.Treeview(self.main_area, columns=columns, show="headings", height=20)
        
        tree.heading("id", text="#")
        tree.heading("type", text="نوع الأصل")
        tree.heading("name", text="الاسم")
        tree.heading("value", text="القيمة (ج.س)")
        tree.heading("location", text="الموقع")
        tree.heading("status", text="الحالة")
        
        tree.column("id", width=60, anchor=tk.CENTER)
        tree.column("type", width=150)
        tree.column("name", width=220)
        tree.column("value", width=130, anchor=tk.E)
        tree.column("location", width=160)
        tree.column("status", width=100, anchor=tk.CENTER)
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.main_area, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # تحميل البيانات من قاعدة البيانات
        self.cursor.execute("SELECT id, asset_type, asset_name, original_value, location, status FROM assets ORDER BY id")
        for row in self.cursor.fetchall():
            tree.insert("", tk.END, values=(row[0], row[1], row[2], f"{row[3]:,}", row[4], row[5]))
        
        # ترتيب العناصر
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # وظائف إدارة اللاعبين
    def add_player(self):
        """إضافة لاعب جديد"""
        player_window = tk.Toplevel(self.root)
        player_window.title("تسجيل لاعب جديد")
        player_window.geometry("500x380")
        player_window.resizable(False, False)
        
        main_frame = ttk.Frame(player_window, padding=25)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="اسم اللاعب:", font=("Arial", 11)).grid(row=0, column=0, sticky=tk.W, pady=12)
        name_entry = ttk.Entry(main_frame, width=35, font=("Arial", 11))
        name_entry.grid(row=0, column=1, pady=12)
        
        ttk.Label(main_frame, text="المركز:", font=("Arial", 11)).grid(row=1, column=0, sticky=tk.W, pady=12)
        position_entry = ttk.Entry(main_frame, width=35, font=("Arial", 11))
        position_entry.grid(row=1, column=1, pady=12)
        
        ttk.Label(main_frame, text="قيمة العقد (ج.س):", font=("Arial", 11)).grid(row=2, column=0, sticky=tk.W, pady=12)
        value_entry = ttk.Entry(main_frame, width=35, font=("Arial", 11))
        value_entry.grid(row=2, column=1, pady=12)
        
        def save_player():
            name = name_entry.get().strip()
            position = position_entry.get().strip()
            try:
                value = float(value_entry.get() or 0)
            except:
                messagebox.showerror("خطأ", "يرجى إدخال قيمة رقمية صحيحة")
                return
            
            if not name:
                messagebox.showerror("خطأ", "يرجى إدخال اسم اللاعب")
                return
            
            self.cursor.execute('''
                INSERT INTO players (name, position, contract_value, remaining_amount, contract_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, position, value, value, datetime.now().strftime("%Y-%m-%d")))
            self.conn.commit()
            
            messagebox.showinfo("نجاح", f"تم تسجيل اللاعب {name} بنجاح")
            player_window.destroy()
            self.view_player_debts()
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=30)
        
        ttk.Button(btn_frame, text="تسجيل", command=save_player, width=14).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="إلغاء", command=player_window.destroy, width=14).pack(side=tk.LEFT, padx=10)
    
    def view_player_debts(self):
        """عرض مستحقات اللاعبين"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="مستحقات اللاعبين", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text="حقوق تسجيل اللاعبين والأقساط المستحقة", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # زر الإضافة
        btn_frame = ttk.Frame(self.main_area)
        btn_frame.pack(fill=tk.X, padx=30, pady=(0, 15))
        
        ttk.Button(btn_frame, text="إضافة لاعب جديد", 
                  command=self.add_player, width=20).pack(side=tk.LEFT)
        
        # جدول المستحقات
        columns = ("id", "name", "position", "contract", "paid", "remaining", "status")
        tree = ttk.Treeview(self.main_area, columns=columns, show="headings", height=20)
        
        tree.heading("id", text="#")
        tree.heading("name", text="اسم اللاعب")
        tree.heading("position", text="المركز")
        tree.heading("contract", text="قيمة العقد")
        tree.heading("paid", text="المدفوع")
        tree.heading("remaining", text="المتبقي")
        tree.heading("status", text="الحالة")
        
        tree.column("id", width=50, anchor=tk.CENTER)
        tree.column("name", width=180)
        tree.column("position", width=120)
        tree.column("contract", width=130, anchor=tk.E)
        tree.column("paid", width=130, anchor=tk.E)
        tree.column("remaining", width=130, anchor=tk.E)
        tree.column("status", width=100, anchor=tk.CENTER)
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.main_area, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # تحميل البيانات
        self.cursor.execute("SELECT id, name, position, contract_value, paid_amount, remaining_amount, status FROM players ORDER BY id")
        for row in self.cursor.fetchall():
            tree.insert("", tk.END, values=(
                row[0], row[1], row[2], f"{row[3]:,}", f"{row[4]:,}", f"{row[5]:,}", row[6]
            ))
        
        # ترتيب العناصر
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # التقارير المالية
    def trial_balance(self):
        """ميزان المراجعة"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="ميزان المراجعة", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text=f"حتى تاريخ: {datetime.now().strftime('%d/%m/%Y')}", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # جدول ميزان المراجعة
        columns = ("account", "debit", "credit")
        tree = ttk.Treeview(self.main_area, columns=columns, show="headings", height=25)
        
        tree.heading("account", text="الحساب")
        tree.heading("debit", text="مدين")
        tree.heading("credit", text="دائن")
        
        tree.column("account", width=450)
        tree.column("debit", width=150, anchor=tk.E)
        tree.column("credit", width=150, anchor=tk.E)
        
        # إضافة البيانات
        accounts_data = [
            ("النقدية والبنوك", "57,177,550", "0"),
            ("الأصول الثابتة", "2,920,500,000", "0"),
            ("حقوق اللاعبين", "64,530,000", "0"),
            ("الدائنون (مستحقات)", "0", "24,530,000"),
            ("إيرادات العضوية", "0", "0"),
            ("إيرادات الإيجار", "0", "10,065,000"),
            ("تبرعات وهبات", "0", "3,000,000"),
            ("إيرادات أخرى", "0", "900,000"),
            ("المصروفات الإدارية", "2,680,000", "0"),
            ("مصروفات الصيانة", "5,105,000", "0"),
            ("المصروفات الرياضية", "21,967,500", "0"),
            ("المصروفات الثقافية", "3,053,000", "0"),
        ]
        
        total_debit = 0
        total_credit = 0
        
        for account, debit, credit in accounts_data:
            debit_val = int(debit.replace(',', '')) if debit != "0" else 0
            credit_val = int(credit.replace(',', '')) if credit != "0" else 0
            total_debit += debit_val
            total_credit += credit_val
            tree.insert("", tk.END, values=(account, debit, credit))
        
        # الإجماليات
        tree.insert("", tk.END, values=("", "", ""), tags=('separator',))
        tree.insert("", tk.END, values=("الإجماليات", f"{total_debit:,}", f"{total_credit:,}"), tags=('total',))
        
        tree.tag_configure('separator', background='#ecf0f1')
        tree.tag_configure('total', background='#3498db', foreground='white', font=('Arial', 10, 'bold'))
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.main_area, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # ترتيب العناصر
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ملخص
        summary_frame = ttk.Frame(self.main_area)
        summary_frame.pack(fill=tk.X, padx=30, pady=10)
        
        ttk.Label(summary_frame, text=f"إجمالي المدين: {total_debit:,} ج.س", 
                 font=("Arial", 11, "bold"), foreground="#27ae60").pack(side=tk.LEFT, padx=15)
        ttk.Label(summary_frame, text=f"إجمالي الدائن: {total_credit:,} ج.س", 
                 font=("Arial", 11, "bold"), foreground="#e74c3c").pack(side=tk.LEFT, padx=15)
    
    def income_statement(self):
        """قائمة الدخل"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="قائمة الدخل", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text=f"للفترة المنتهية في: {datetime.now().strftime('%d/%m/%Y')}", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # إنشاء إطار للجدول
        table_frame = ttk.Frame(self.main_area)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        # الحسابات
        items = [
            ("", "الإيرادات", ""),
            ("", "  إيرادات الإيجار", "10,065,000"),
            ("", "  تبرعات وهبات", "3,000,000"),
            ("", "  إيرادات أخرى", "900,000"),
            ("", "", ""),
            ("", "إجمالي الإيرادات", "13,965,000"),
            ("", "", ""),
            ("", "المصروفات", ""),
            ("", "  المصروفات الإدارية", "2,680,000"),
            ("", "  مصروفات الصيانة", "5,105,000"),
            ("", "  المصروفات الرياضية", "21,967,500"),
            ("", "  المصروفات الثقافية", "3,053,000"),
            ("", "", ""),
            ("", "إجمالي المصروفات", "32,805,500"),
            ("", "", ""),
            ("", "صافي الخسارة", "(18,840,500)"),
        ]
        
        # إنشاء الجدول باستخدام شجرة
        columns = ("desc", "amount1", "amount2")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        tree.heading("desc", text="")
        tree.heading("amount1", text="")
        tree.heading("amount2", text="المبلغ (ج.س)")
        
        tree.column("desc", width=300, anchor=tk.W)
        tree.column("amount1", width=150)
        tree.column("amount2", width=150, anchor=tk.E)
        
        for desc, amount1, amount2 in items:
            if "إجمالي" in desc or "صافي" in desc:
                tree.insert("", tk.END, values=(desc, amount1, amount2), tags=('total',))
            elif desc.strip() == "":
                tree.insert("", tk.END, values=("", "", ""), tags=('spacer',))
            else:
                tree.insert("", tk.END, values=(desc, amount1, amount2))
        
        tree.tag_configure('total', font=('Arial', 10, 'bold'), background='#e3f2fd')
        tree.tag_configure('spacer', height=5)
        
        tree.pack(fill=tk.BOTH, expand=True)
    
    def balance_sheet(self):
        """الميزانية العمومية"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="الميزانية العمومية", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text=f"حتى تاريخ: {datetime.now().strftime('%d/%m/%Y')}", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # إنشاء إطارين جنب بعض (الأصول | الخصوم وحقوق الملكية)
        main_frame = ttk.Frame(self.main_area)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        # الجانب الأيسر - الأصول
        assets_frame = ttk.LabelFrame(main_frame, text="الأصول", padding=15)
        assets_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        assets_data = [
            ("الأصول المتداولة:", "", ""),
            ("  النقدية", "57,177,550", ""),
            ("", "", ""),
            ("الأصول الثابتة:", "", ""),
            ("  الأراضي", "400,000,000", ""),
            ("  المباني والمنشآت", "2,400,000,000", ""),
            ("  وسائل النقل", "120,500,000", ""),
            ("", "", ""),
            ("إجمالي الأصول الثابتة", "2,920,500,000", ""),
            ("", "", ""),
            ("الأصول غير الملموسة:", "", ""),
            ("  حقوق تسجيل اللاعبين", "64,530,000", ""),
            ("", "", ""),
            ("إجمالي الأصول", "", "3,042,207,550"),
        ]
        
        self._create_financial_table(assets_frame, assets_data)
        
        # الجانب الأيمن - الخصوم وحقوق الملكية
        liabilities_frame = ttk.LabelFrame(main_frame, text="الخصوم وحقوق الملكية", padding=15)
        liabilities_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))
        
        liabilities_data = [
            ("الخصوم المتداولة:", "", ""),
            ("  الدائنون (مستحقات اللاعبين)", "24,530,000", ""),
            ("", "", ""),
            ("إجمالي الخصوم", "", "24,530,000"),
            ("", "", ""),
            ("حقوق الملكية:", "", ""),
            ("  رأس المال", "3,000,000,000", ""),
            ("  الأرباح المحتجزة", "(18,840,500)", ""),
            ("", "", ""),
            ("إجمالي حقوق الملكية", "", "2,981,159,500"),
            ("", "", ""),
            ("إجمالي الخصوم وحقوق الملكية", "", "3,005,689,500"),
        ]
        
        self._create_financial_table(liabilities_frame, liabilities_data)
    
    def _create_financial_table(self, parent, data):
        """إنشاء جدول مالي منسق"""
        for desc, amount1, amount2 in 
            row_frame = ttk.Frame(parent)
            row_frame.pack(fill=tk.X, pady=2)
            
            # تحديد التنسيق حسب نوع السطر
            font_weight = "bold" if "إجمالي" in desc or "الأصول" in desc or "الخصوم" in desc else "normal"
            fg_color = "red" if "(" in amount2 else ("black" if amount2 else "#2c3e50")
            
            ttk.Label(row_frame, text=desc, width=38, anchor=tk.W, 
                     font=("Arial", 10, font_weight)).pack(side=tk.LEFT, padx=5)
            ttk.Label(row_frame, text=amount1, width=15, anchor=tk.E, 
                     font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
            ttk.Label(row_frame, text=amount2, width=18, anchor=tk.E, 
                     font=("Arial", 10, "bold" if amount2 else "normal"),
                     foreground=fg_color).pack(side=tk.LEFT, padx=5)
    
    def rental_report(self):
        """تقرير الإيجارات"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="تقرير إيرادات الإيجار", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text="العقارات المؤجرة وتفاصيل السداد", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # جدول الإيجارات
        columns = ("tenant", "property", "amount", "period", "date", "status")
        tree = ttk.Treeview(self.main_area, columns=columns, show="headings", height=22)
        
        tree.heading("tenant", text="اسم المستأجر")
        tree.heading("property", text="نوع العقار")
        tree.heading("amount", text="المبلغ")
        tree.heading("period", text="الفترة")
        tree.heading("date", text="تاريخ السداد")
        tree.heading("status", text="الحالة")
        
        tree.column("tenant", width=160)
        tree.column("property", width=140)
        tree.column("amount", width=120, anchor=tk.E)
        tree.column("period", width=130)
        tree.column("date", width=110, anchor=tk.CENTER)
        tree.column("status", width=90, anchor=tk.CENTER)
        
        # بيانات الإيجارات (من البيانات الفعلية للنادي)
        rental_data = [
            ("طارق زياد", "دكان", "120,000", "أغسطس 2025", "05-08-2025", "مدفوع"),
            ("كمال", "مركز تدريب", "500,000", "أغسطس 2025", "06-08-2025", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "أغسطس 2025", "05-08-2025", "مدفوع"),
            ("عصام", "دكان", "100,000", "سبتمبر 2025", "11-09-2025", "مدفوع"),
            ("مركز معا", "مركز تدريب", "1,000,000", "سبتمبر-أكتوبر", "05-09-2025", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "سبتمبر 2025", "05-09-2025", "مدفوع"),
            ("طارق زياد", "دكان", "120,000", "سبتمبر 2025", "29-09-2025", "مدفوع"),
            ("مركز معا", "مركز تدريب", "2,000,000", "نوفمبر-فبراير", "30-09-2025", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "أكتوبر 2025", "05-10-2025", "مدفوع"),
            ("الروضة", "روضة أطفال", "250,000", "أكتوبر 2025", "30-10-2025", "مدفوع"),
            ("طارق زياد", "دكان", "120,000", "نوفمبر 2025", "29-11-2025", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "نوفمبر 2025", "05-11-2025", "مدفوع"),
            ("الروضة", "روضة أطفال", "250,000", "نوفمبر 2025", "30-11-2025", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "ديسمبر 2025", "05-12-2025", "مدفوع"),
            ("عصام", "دكان", "150,000", "ديسمبر 2025", "05-12-2025", "مدفوع"),
            ("الروضة", "روضة أطفال", "250,000", "ديسمبر 2025", "31-12-2025", "مدفوع"),
            ("طارق زياد", "دكان", "120,000", "يناير 2026", "18-01-2026", "مدفوع"),
            ("البئر", "بئر مياه", "300,000", "يناير 2026", "14-01-2026", "مدفوع"),
            ("الحافلة", "حافلة نقل", "2,400,000", "أكتوبر-ديسمبر", "30-12-2025", "مدفوع"),
        ]
        
        # إدخال البيانات
        total = 0
        for row in rental_data:
            tree.insert("", tk.END, values=row)
            total += int(row[2].replace(',', ''))
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.main_area, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # ترتيب العناصر
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ملخص الإيرادات
        summary_frame = ttk.Frame(self.main_area)
        summary_frame.pack(fill=tk.X, padx=30, pady=10)
        
        ttk.Label(summary_frame, text=f"إجمالي إيرادات الإيجار: {total:,} ج.س", 
                 font=("Arial", 12, "bold"), foreground="#27ae60").pack(side=tk.RIGHT)
    
    def view_journal(self):
        """عرض دفتر اليومية"""
        # تنظيف المنطقة الرئيسية
        for widget in self.main_area.winfo_children():
            widget.destroy()
        
        # العنوان
        header = ttk.Frame(self.main_area)
        header.pack(fill=tk.X, padx=30, pady=20)
        
        ttk.Label(header, text="دفتر اليومية", 
                 font=("Arial", 18, "bold"), foreground="#2c3e50").pack(anchor=tk.W)
        ttk.Label(header, text="القيود المحاسبية اليومية", 
                 foreground="#7f8c8d").pack(anchor=tk.W, pady=(5, 0))
        
        # جدول اليومية
        columns = ("date", "desc", "debit", "credit", "amount", "ref")
        tree = ttk.Treeview(self.main_area, columns=columns, show="headings", height=22)
        
        tree.heading("date", text="التاريخ")
        tree.heading("desc", text="البيان")
        tree.heading("debit", text="الحساب المدين")
        tree.heading("credit", text="الحساب الدائن")
        tree.heading("amount", text="المبلغ")
        tree.heading("ref", text="المرجع")
        
        tree.column("date", width=100, anchor=tk.CENTER)
        tree.column("desc", width=250)
        tree.column("debit", width=150)
        tree.column("credit", width=150)
        tree.column("amount", width=120, anchor=tk.E)
        tree.column("ref", width=100, anchor=tk.CENTER)
        
        # تحميل البيانات من قاعدة البيانات
        self.cursor.execute("""
            SELECT date, description, debit_account, credit_account, amount, reference 
            FROM journal_entries ORDER BY date DESC LIMIT 50
        """)
        
        for row in self.cursor.fetchall():
            tree.insert("", tk.END, values=(
                row[0], row[1], row[2], row[3], f"{row[4]:,}", row[5] or "-"
            ))
        
        # شريط التمرير
        scrollbar = ttk.Scrollbar(self.main_area, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # ترتيب العناصر
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def add_journal_entry(self):
        """إضافة قيد يومية"""
        entry_window = tk.Toplevel(self.root)
        entry_window.title("قيد يومية جديد")
        entry_window.geometry("650x500")
        entry_window.resizable(False, False)
        
        main_frame = ttk.Frame(entry_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # الحقول
        fields = [
            ("التاريخ:", "date_entry", datetime.now().strftime("%Y-%m-%d")),
            ("البيان:", "desc_entry", ""),
            ("الحساب المدين:", "debit_combo", ["النقدية", "البنك", "الأصول الثابتة", "حقوق اللاعبين", "مصاريف إدارية", "مصاريف صيانة", "مصاريف رياضية", "مصاريف ثقافية"]),
            ("الحساب الدائن:", "credit_combo", ["النقدية", "البنك", "الدائنون", "إيرادات عضوية", "إيرادات إيجار", "تبرعات", "إيرادات أخرى"]),
            ("المبلغ (ج.س):", "amount_entry", ""),
            ("المرجع:", "ref_entry", ""),
            ("نوع القيد:", "type_combo", ["إيراد", "مصروف", "تحويل", "أصل", "خصم"])
        ]
        
        entries = {}
        
        for i, (label, var_name, values) in enumerate(fields):
            ttk.Label(main_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, padx=10, pady=8, sticky=tk.W)
            
            if isinstance(values, list):
                combo = ttk.Combobox(main_frame, width=40, state="readonly", font=("Arial", 10))
                combo['values'] = values
                combo.set(values[0])
                combo.grid(row=i, column=1, padx=10, pady=8, sticky=tk.W)
                entries[var_name] = combo
            else:
                entry = ttk.Entry(main_frame, width=42, font=("Arial", 10))
                entry.insert(0, values)
                entry.grid(row=i, column=1, padx=10, pady=8, sticky=tk.W)
                entries[var_name] = entry
        
        def save_entry():
            try:
                date = entries["date_entry"].get().strip()
                desc = entries["desc_entry"].get().strip()
                debit = entries["debit_combo"].get().strip()
                credit = entries["credit_combo"].get().strip()
                amount = float(entries["amount_entry"].get().strip() or 0)
                ref = entries["ref_entry"].get().strip()
                entry_type = entries["type_combo"].get().strip()
                
                if not all([date, desc, debit, credit, amount > 0]):
                    messagebox.showerror("خطأ", "يرجى ملء جميع الحقول المطلوبة وإدخال مبلغ صحيح")
                    return
                
                self.cursor.execute('''
                    INSERT INTO journal_entries (date, description, debit_account, credit_account, 
                                               amount, reference, entry_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (date, desc, debit, credit, amount, ref, entry_type))
                self.conn.commit()
                
                messagebox.showinfo("نجاح", "تم تسجيل القيد بنجاح")
                entry_window.destroy()
                self.view_journal()
                
            except ValueError:
                messagebox.showerror("خطأ", "يرجى إدخال مبلغ رقمي صحيح")
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل الحفظ: {str(e)}")
        
        # أزرار الحفظ والإلغاء
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=25)
        
        ttk.Button(btn_frame, text="حفظ", command=save_entry, width=12).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="إلغاء", command=entry_window.destroy, width=12).pack(side=tk.LEFT, padx=10)
    
    def __del__(self):
        """إغلاق اتصال قاعدة البيانات عند إغلاق البرنامج"""
        try:
            if hasattr(self, 'conn') and self.conn:
                self.conn.close()
        except:
            pass

# تشغيل التطبيق
if __name__ == "__main__":
    root = tk.Tk()
    app = YouthClubAccountingSystem(root)
    root.mainloop()