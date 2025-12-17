import tkinter as tk
from tkinter import messagebox
import tkinter.ttk as ttk
import sqlite3
import math
from datetime import datetime, timedelta, date
from calendar import monthrange
import sys

# --- 20 种颜色主题定义 ---
THEME_LIST = [
    # 1. 紫罗兰 (当前暖色主题)
    {"name": "紫罗兰之梦 (当前)", "accent": '#7B1FA2', "light_accent": '#E1BEE7', "weekend": '#FCE4EC', "bg": '#FBF8F0'},
    # 2. 珊瑚橙
    {"name": "珊瑚橙光", "accent": '#FF5722', "light_accent": '#FFCCBC', "weekend": '#FFF3E0', "bg": '#FBF8F0'},
    # 3. 森林绿
    {"name": "森林绿意", "accent": '#388E3C', "light_accent": '#C8E6C9', "weekend": '#F1F8E9', "bg": '#FFFFFF'},
    # 4. 海洋蓝 (回归中性冷色)
    {"name": "海洋之潮", "accent": '#1976D2', "light_accent": '#BBDEFB', "weekend": '#E3F2FD', "bg": '#F5F5F5'},
    # 5. 温暖红
    {"name": "温暖火焰", "accent": '#D32F2F', "light_accent": '#FFCDD2', "weekend": '#FFEBEE', "bg": '#FBF8F0'},
    # 6. 柠檬黄
    {"name": "柠檬汽水", "accent": '#FBC02D', "light_accent": '#FFF9C4', "weekend": '#FFFDE7', "bg": '#FFFFFF'},
    # 7. 摩卡棕
    {"name": "摩卡咖啡", "accent": '#5D4037', "light_accent": '#D7CCC8', "weekend": '#FBEAE3', "bg": '#F5F5F5'},
    # 8. 樱花粉 (比紫罗兰更粉)
    {"name": "樱花季节", "accent": '#E91E63', "light_accent": '#F8BBD0', "weekend": '#FCE4EC', "bg": '#FBF8F0'},
    # 9. 鹅卵石灰 (中性主题)
    {"name": "鹅卵石灰", "accent": '#616161', "light_accent": '#EEEEEE', "weekend": '#FAFAFA', "bg": '#F0F0F0'},
    # 10. 翠绿玉
    {"name": "翠绿玉石", "accent": '#009688', "light_accent": '#B2DFDB', "weekend": '#E0F2F1', "bg": '#FFFFFF'},
    # 11. 活力黄 (深黄)
    {"name": "活力之光", "accent": '#FFD600', "light_accent": '#FFFDE7', "weekend": '#FFF9C4', "bg": '#FBF8F0'},
    # 12. 靛蓝夜
    {"name": "靛蓝夜晚", "accent": '#303F9F', "light_accent": '#C5CAE9', "weekend": '#E8EAF6', "bg": '#F5F5F5'},
    # 13. 浅橙色
    {"name": "浅橙奶油", "accent": '#FF9800', "light_accent": '#FFE0B2', "weekend": '#FFF3E0', "bg": '#FFFFFF'},
    # 14. 丁香紫
    {"name": "丁香花", "accent": '#9C27B0', "light_accent": '#E1BEE7', "weekend": '#F3E5F5', "bg": '#FBF8F0'},
    # 15. 卡其色 (偏土色)
    {"name": "大地卡其", "accent": '#A1887F', "light_accent": '#D7CCC8', "weekend": '#F5F5F5', "bg": '#F0F0F0'},
    # 16. 蓝绿色
    {"name": "清新薄荷", "accent": '#00BCD4', "light_accent": '#B2EBF2', "weekend": '#E0F7FA', "bg": '#FFFFFF'},
    # 17. 深勃艮第
    {"name": "深勃艮第", "accent": '#880E4F', "light_accent": '#F8BBD0', "weekend": '#FCE4EC', "bg": '#F5F5F5'},
    # 18. 金沙色
    {"name": "金沙滩", "accent": '#FFA000', "light_accent": '#FFECB3', "weekend": '#FFF8E1', "bg": '#FBF8F0'},
    # 19. 深海绿
    {"name": "深海墨绿", "accent": '#43A047', "light_accent": '#C8E6C9', "weekend": '#E8F5E9', "bg": '#FFFFFF'},
    # 20. 浅灰蓝
    {"name": "柔和灰蓝", "accent": '#78909C', "light_accent": '#CFD8DC', "weekend": '#ECEFF1', "bg": '#F0F0F0'},
]

# --- 数据库管理类 (保持不变) ---
class DatabaseManager:
    # (此处省略 DatabaseManager 类的所有方法，与上一个版本完全相同)
    def __init__(self, db_name="schedule.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_table()

    def _connect(self): 
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.cursor = self.conn.cursor()
        except sqlite3.Error as e:
            print(f"数据库连接失败: {e}")

    def _create_table(self):
        """创建 schedules 和 arrangements 两个表。"""
        if self.cursor:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    arrangement_id TEXT NOT NULL,  
                    schedule_date TEXT NOT NULL,  
                    person TEXT,
                    location TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    start_dt TEXT,  
                    end_dt TEXT,    
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS arrangements (
                    arrangement_id TEXT PRIMARY KEY,
                    person TEXT,
                    location TEXT,
                    duration REAL,
                    total_sessions REAL,
                    start_datetime TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.conn.commit()
            
    def get_all_schedules(self):
        """获取所有排课记录，用于冲突检测"""
        if self.cursor:
            self.cursor.execute(
                "SELECT start_dt, end_dt FROM schedules"
            )
            return self.cursor.fetchall()
        return []

    def insert_arrangement_metadata(self, arrangement_id, person, location, duration, total_sessions, start_dt):
        """插入排课批次的元数据"""
        sql = """
            INSERT INTO arrangements (arrangement_id, person, location, duration, total_sessions, start_datetime)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        data = (arrangement_id, person, location, duration, total_sessions, start_dt.strftime("%Y-%m-%d %H:%M"))
        if self.cursor:
            self.cursor.execute(sql, data)
            self.conn.commit()

    def insert_schedule(self, data):
        """插入单条排课记录"""
        sql = """
            INSERT INTO schedules (arrangement_id, schedule_date, person, location, start_time, end_time, start_dt, end_dt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        if self.cursor:
            self.cursor.execute(sql, data)
            self.conn.commit()

    def get_schedules_in_month(self, year, month):
        """获取指定月份的所有排课记录，返回字典：{日期: [(人物, 开始时间, 结束时间), ...]}"""
        if self.cursor:
            start_of_month = f"{year}-{month:02d}-%"
            self.cursor.execute(
                "SELECT schedule_date, person, start_time, end_time FROM schedules WHERE schedule_date LIKE ? ORDER BY schedule_date, start_time", 
                (start_of_month,)
            )
            results = self.cursor.fetchall()
            
            schedules_by_day = {}
            for date_str, person, start_time, end_time in results:
                if date_str not in schedules_by_day:
                    schedules_by_day[date_str] = []
                schedules_by_day[date_str].append((person, start_time, end_time))
            return schedules_by_day
        return {}
    
    def get_monthly_total_duration(self, year, month):
        """计算指定月份的总课时（小时）"""
        if self.cursor:
            start_of_month_date = f"{year}-{month:02d}-01"
            end_of_month_date = f"{year}-{month:02d}-{monthrange(year, month)[1]}"
            
            sql = """
                SELECT SUM(
                    (julianday(end_dt) - julianday(start_dt)) * 24 
                ) 
                FROM schedules 
                WHERE schedule_date BETWEEN ? AND ?
            """
            self.cursor.execute(sql, (start_of_month_date, end_of_month_date))
            result = self.cursor.fetchone()
            
            return result[0] if result and result[0] is not None else 0.0
        return 0.0

    def get_all_arrangements(self):
        """获取所有排课批次信息，用于左侧管理列表"""
        sql = """
            SELECT arrangement_id, person, total_sessions, start_datetime 
            FROM arrangements
            ORDER BY created_at DESC
        """
        if self.cursor:
            self.cursor.execute(sql)
            return self.cursor.fetchall()
        return []

    def delete_arrangement_by_id(self, arrangement_id):
        """根据 arrangement_id 删除对应批次的所有课程和元数据"""
        if self.cursor:
            self.cursor.execute("DELETE FROM schedules WHERE arrangement_id = ?", (arrangement_id,))
            schedules_deleted = self.cursor.rowcount
            
            self.cursor.execute("DELETE FROM arrangements WHERE arrangement_id = ?", (arrangement_id,))
            arrangements_deleted = self.cursor.rowcount 
            
            self.conn.commit()
            return schedules_deleted, arrangements_deleted

    def get_schedule_by_date(self, date_str):
        """获取指定日期的排课详情。"""
        if self.cursor:
            self.cursor.execute(
                "SELECT person, location, start_time, end_time FROM schedules WHERE schedule_date = ? ORDER BY start_time", 
                (date_str,)
            )
            results = self.cursor.fetchall()
            
            if results:
                details = []
                for i, result in enumerate(results):
                    detail = (
                        f"--- 课程 {i+1} ---\n"
                        f"人物: {result[0]}\n"
                        f"地点: {result[1]}\n"
                        f"时间: [{result[2]}-{result[3]}]"
                    )
                    details.append(detail)
                return "\n\n".join(details)
        return "当日无排课信息。"

    def clear_all_data(self):
        """清除所有排课数据和批次元数据"""
        if self.cursor:
            self.cursor.execute("DELETE FROM schedules")
            schedules_count = self.cursor.rowcount
            self.cursor.execute("DELETE FROM arrangements")
            arrangements_count = self.cursor.rowcount
            self.conn.commit()
            return schedules_count + arrangements_count
        return 0

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()

# --- 主应用程序类 ---
class DBSchedulerApp:
    def __init__(self, master):
        self.master = master
        master.title("专用排课软件_V1")
        master.resizable(True, True) 
        
        self.style = ttk.Style()
        self.style.theme_use('clam') 

        self.db = DatabaseManager()

        # --- 颜色和字体变量初始化 ---
        self.COLOR_ACCENT = None
        self.COLOR_LIGHT_ACCENT = None
        self.COLOR_WEEKEND_BG = None
        self.COLOR_PRIMARY_BG = None 
        self.COLOR_CALENDAR_BG = '#FFFFFF' 
        self.COLOR_SELECTED = None 
        self.COLOR_NORMAL = self.COLOR_CALENDAR_BG 
        
        self.COLOR_DETAIL_FONT = ('Microsoft YaHei', 10) 
        self.COLOR_SCHEDULE_FONT = ('Microsoft YaHei', 9) 
        self.CALENDAR_CELL_WIDTH = 12  
        self.CALENDAR_CELL_HEIGHT = 6 
        
        # --- 变量初始化 (其他不变) ---
        self.person = tk.StringVar(value=" ")
        self.location = tk.StringVar(value=" ")
        self.duration_hours = tk.DoubleVar(value=2.0)
        self.total_sessions = tk.DoubleVar(value=20.0)

        self.weekday_vars = {}
        self.day_names_long = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        for day in self.day_names_long:
            self.weekday_vars[day] = tk.BooleanVar(value=False)

        now = datetime.now()
        self.start_year = tk.IntVar(value=now.year)
        self.start_month = tk.IntVar(value=now.month)
        self.start_day = tk.IntVar(value=now.day)
        self.start_hour_default = tk.IntVar(value=18) 
        self.start_minute_default = tk.IntVar(value=0) 
        
        self.view_year = tk.IntVar(value=now.year)
        self.view_month = tk.IntVar(value=now.month)
        self.current_selected_date = tk.StringVar(value=now.strftime("%Y-%m-%d")) 
        self.schedule_detail_text = tk.StringVar() 
        
        self.session_cost = tk.DoubleVar(value=100.0) 
        self.monthly_sessions_count = tk.DoubleVar(value=0.0) 
        self.monthly_income = tk.DoubleVar(value=0.0) 

        # 预留组件引用
        self.calendar_frame = None 
        self.calendar_buttons = {} 
        self.arrangement_frame = None 
        self.arrangement_canvas = None 
        self.arrangement_list_label = None # 新增引用
        self.monthly_income_label = None    # 新增引用
        
        # 初始应用主题
        self.current_theme = THEME_LIST[0]
        self.apply_theme(self.current_theme)
        
        self.create_widgets()
        self.refresh_calendar_view()
        self.update_schedule_detail(self.current_selected_date.get())
        self.update_arrangement_list() 
        
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def apply_theme(self, theme):
        """根据主题字典动态应用颜色和样式"""
        self.current_theme = theme
        
        self.COLOR_ACCENT = theme["accent"]
        self.COLOR_LIGHT_ACCENT = theme["light_accent"]
        self.COLOR_WEEKEND_BG = theme["weekend"]
        self.COLOR_PRIMARY_BG = theme["bg"]
        self.COLOR_SELECTED = self.COLOR_ACCENT

        # 1. 配置 TTK 样式
        self.style.configure('TFrame', background=self.COLOR_PRIMARY_BG)
        self.style.configure('TLabelframe', 
                             background=self.COLOR_PRIMARY_BG, 
                             foreground='black', 
                             font=('Microsoft YaHei', 10, 'bold'))
        self.style.configure('TLabelframe.Label', 
                             background=self.COLOR_PRIMARY_BG, 
                             foreground=self.COLOR_ACCENT)
        self.style.configure('TButton', 
                             font=('Microsoft YaHei', 10), 
                             background=self.COLOR_ACCENT, 
                             foreground='white', 
                             relief='flat')
        self.style.map('TButton', 
                       background=[('active', self.COLOR_ACCENT)]) 
        self.style.configure('Calendar.TLabel', 
                             background=self.COLOR_PRIMARY_BG, 
                             font=('Microsoft YaHei', 14, 'bold'),
                             foreground=self.COLOR_ACCENT)
        
        # 2. 更新主窗口背景
        self.master.config(bg=self.COLOR_PRIMARY_BG)
        
        # 3. 刷新现有组件颜色
        if hasattr(self, 'control_frame') and self.control_frame.winfo_exists():
            
            # 刷新容器样式
            self.control_frame.config(style='TFrame')
            self.display_frame.config(style='TFrame')
            
            # 刷新 LabelFrame 标题
            for widget in self.control_frame.winfo_children():
                if isinstance(widget, ttk.LabelFrame):
                    widget.config(style='TLabelframe')
                    # 刷新 Checkbutton 的选中颜色
                    if widget.winfo_name().endswith("labelframe3"): # 循环周期 frame
                        for cb in widget.winfo_children():
                            if isinstance(cb, tk.Checkbutton):
                                cb.config(selectcolor=self.COLOR_LIGHT_ACCENT, bg=self.COLOR_PRIMARY_BG)
            
            # 修复：刷新 排课批次安排 标签颜色
            if self.arrangement_list_label:
                 self.arrangement_list_label.config(foreground=self.COLOR_ACCENT, background=self.COLOR_PRIMARY_BG)
            
            # 修复：刷新 当月总收入 标签颜色
            # 需要找到绑定 self.monthly_income 的 Label，假设它在 income_group 的第 3 行第 1 列 (index 2)
            if self.monthly_income_label:
                 self.monthly_income_label.config(foreground=self.COLOR_ACCENT, background=self.COLOR_PRIMARY_BG)
                 
            # 刷新日历和列表
            self.refresh_calendar_view()
            self.update_arrangement_list()
            self.update_schedule_detail(self.current_selected_date.get())
            
        
    def show_theme_selector(self):
        """弹出主题选择窗口"""
        
        top = tk.Toplevel(self.master)
        top.title("选择主题颜色")
        top.transient(self.master)
        top.grab_set() 
        top.config(bg=self.COLOR_PRIMARY_BG)
        
        frame = ttk.Frame(top, padding=10, style='TFrame')
        frame.pack(fill="both", expand=True)

        # 网格布局，每行显示 4 个主题
        for i, theme in enumerate(THEME_LIST):
            row = i // 4
            col = i % 4
            
            theme_frame = tk.Frame(frame, bg=self.COLOR_PRIMARY_BG)
            theme_frame.grid(row=row, column=col, padx=10, pady=10)
            
            # 颜色预览按钮
            btn = tk.Button(theme_frame,
                            text=" ",
                            width=5, height=2,
                            bg=theme["accent"],
                            activebackground=theme["accent"],
                            relief=tk.RAISED,
                            borderwidth=2,
                            command=lambda t=theme: [self.apply_theme(t), top.destroy()])
            btn.pack(pady=2)
            
            # 主题名称标签
            ttk.Label(theme_frame, text=theme["name"].split(' ')[0], 
                      background=self.COLOR_PRIMARY_BG, 
                      foreground='black',
                      font=('Microsoft YaHei', 9)).pack()
            
            # 如果是当前主题，添加标记
            if theme["name"] == self.current_theme["name"]:
                 ttk.Label(theme_frame, text="✅ 当前", 
                      background=self.COLOR_PRIMARY_BG, 
                      foreground=self.COLOR_ACCENT,
                      font=('Microsoft YaHei', 9, 'bold')).pack()

        # 居中显示
        top.update_idletasks()
        width = top.winfo_width()
        height = top.winfo_height()
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (width // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (height // 2)
        top.geometry(f'{width}x{height}+{x}+{y}')


    def on_closing(self):
        self.db.close()
        self.master.destroy()

    def create_widgets(self):
        # 1. 设置主容器，左右分栏
        main_paned = ttk.Panedwindow(self.master, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 2. 左侧：控制面板 
        self.control_frame = ttk.Frame(main_paned, padding=10, style='TFrame')
        self.control_frame.grid_columnconfigure(0, weight=1)
        main_paned.add(self.control_frame, weight=0) 

        # 3. 右侧：日历显示区和详情区 
        self.display_frame = ttk.Frame(main_paned, padding=10, style='TFrame')
        self.display_frame.grid_columnconfigure(0, weight=1)
        self.display_frame.grid_rowconfigure(1, weight=1) 
        main_paned.add(self.display_frame, weight=1) 
        
        # --- 修复：主题切换按钮位置调整 ---
        # 放置在主窗口右上角，与边缘保持一定距离
        theme_button_frame = ttk.Frame(self.master, style='TFrame')
        # 将 y 坐标增加，使其与日历导航栏不重合
        theme_button_frame.place(relx=1.0, rely=0.0, anchor='ne', x=-180, y=23)
        
        ttk.Button(theme_button_frame, 
                   text="🖌️ ", 
                   command=self.show_theme_selector, 
                   width=8,
                   style='TButton').pack(side=tk.RIGHT)
        
        
        # --- 绘制左侧控件 ---
        row_num = 0
        
        # A. 课程设置
        task_frame = ttk.LabelFrame(self.control_frame, text="📝 课程及时间设置", padding=15, style='TLabelframe')
        task_frame.grid(row=row_num, column=0, sticky=tk.W+tk.E, pady=(15, 25)) 
        
        inner_row = 0
        ttk.Label(task_frame, text="人物:").grid(row=inner_row, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(task_frame, textvariable=self.person, width=10).grid(row=inner_row, column=1, padx=5, pady=8, sticky=tk.W)
        ttk.Label(task_frame, text="地点:").grid(row=inner_row, column=2, sticky=tk.W, padx=15, pady=8)
        ttk.Entry(task_frame, textvariable=self.location, width=10).grid(row=inner_row, column=3, padx=5, pady=8, sticky=tk.W)
        inner_row += 1

        ttk.Label(task_frame, text="持续时间(H):").grid(row=inner_row, column=0, sticky=tk.W, padx=5, pady=8)
        tk.Spinbox(task_frame, from_=0.5, to=8.0, increment=0.5, textvariable=self.duration_hours, width=5).grid(row=inner_row, column=1, padx=5, pady=8, sticky=tk.W)
        ttk.Label(task_frame, text="总节数(H):").grid(row=inner_row, column=2, sticky=tk.W, padx=15, pady=8)
        tk.Spinbox(task_frame, from_=1.0, to=1000.0, increment=1.0, textvariable=self.total_sessions, width=5).grid(row=inner_row, column=3, padx=5, pady=8, sticky=tk.W)
        inner_row += 1
        
        ttk.Label(task_frame, text="开始时间:").grid(row=inner_row, column=0, sticky=tk.W, padx=5, pady=8)
        
        time_frame = ttk.Frame(task_frame, style='TFrame')
        time_frame.grid(row=inner_row, column=1, columnspan=3, sticky=tk.W)
        
        tk.Spinbox(time_frame, from_=0, to=23, textvariable=self.start_hour_default, width=3).pack(side=tk.LEFT)
        ttk.Label(time_frame, text="时").pack(side=tk.LEFT, padx=(2, 5))
        tk.Spinbox(time_frame, from_=0, to=59, textvariable=self.start_minute_default, width=3).pack(side=tk.LEFT)
        ttk.Label(time_frame, text="分").pack(side=tk.LEFT, padx=(2, 5))
        inner_row += 1
        
        row_num += 1

        # B. 首次起始日期设置
        date_time_frame = ttk.LabelFrame(self.control_frame, text="📅 首次排课日期", padding=15, style='TLabelframe')
        date_time_frame.grid(row=row_num, column=0, sticky=tk.W+tk.E, pady=(0, 25))
        
        ttk.Label(date_time_frame, text="日期:").pack(side=tk.LEFT, padx=(5, 5))
        tk.Spinbox(date_time_frame, from_=2020, to=2030, textvariable=self.start_year, width=4).pack(side=tk.LEFT)
        ttk.Label(date_time_frame, text="年").pack(side=tk.LEFT)
        tk.Spinbox(date_time_frame, from_=1, to=12, textvariable=self.start_month, width=3).pack(side=tk.LEFT, padx=(3,0))
        ttk.Label(date_time_frame, text="月").pack(side=tk.LEFT)
        tk.Spinbox(date_time_frame, from_=1, to=31, textvariable=self.start_day, width=3).pack(side=tk.LEFT, padx=(3,0))
        ttk.Label(date_time_frame, text="日").pack(side=tk.LEFT)
        row_num += 1

        # C. 循环周期设置
        weekday_group = ttk.LabelFrame(self.control_frame, text="🔄 循环周期 (点击变色)", padding=15, style='TLabelframe')
        weekday_group.grid(row=row_num, column=0, sticky=tk.W+tk.E, pady=(0, 25))

        day_names_short = ["一", "二", "三", "四", "五", "六", "日"]
        for i, day in enumerate(self.day_names_long):
            tk.Checkbutton(weekday_group, 
                           text=day_names_short[i], 
                           variable=self.weekday_vars[day], 
                           relief=tk.FLAT, 
                           bg=self.COLOR_PRIMARY_BG,
                           selectcolor=self.COLOR_LIGHT_ACCENT, 
                           font=('Microsoft YaHei', 9),
                           indicatoron=0, 
                           width=3
                          ).pack(side=tk.LEFT, padx=5, pady=5)
        row_num += 1

        # D. 操作按钮
        button_frame = ttk.Frame(self.control_frame, style='TFrame')
        button_frame.grid(row=row_num, column=0, sticky=tk.W+tk.E, pady=15)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(button_frame, text="✅ 计算并排课", command=self.write_to_database, style='TButton').grid(row=0, column=0, padx=5, sticky=tk.W+tk.E)
        ttk.Button(button_frame, text="❌ 一键清除所有排课", command=self.clear_all_schedules, style='TButton').grid(row=0, column=1, padx=5, sticky=tk.W+tk.E)
        row_num += 1
        
        # E. 排课批次管理列表 
        # 修复：保存引用以便在 apply_theme 中刷新颜色
        self.arrangement_list_label = ttk.Label(self.control_frame, text="📑 当前排课批次安排", font=('Microsoft YaHei', 10, 'bold'), foreground=self.COLOR_ACCENT, background=self.COLOR_PRIMARY_BG)
        self.arrangement_list_label.grid(row=row_num, column=0, sticky=tk.W, pady=(15, 5))
        row_num += 1
        
        # Canvas 实现可滚动列表
        # 初始背景使用主题色
        self.arrangement_canvas = tk.Canvas(self.control_frame, borderwidth=1, relief=tk.RIDGE, background=self.COLOR_PRIMARY_BG, height=200)
        self.arrangement_canvas.grid(row=row_num, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        self.control_frame.grid_rowconfigure(row_num, weight=1) 

        self.arrangement_frame = ttk.Frame(self.arrangement_canvas, style='TFrame')
        
        def on_canvas_resize(event):
            self.arrangement_canvas.itemconfigure(window_id, width=event.width) 
            self.arrangement_canvas.configure(scrollregion=self.arrangement_canvas.bbox("all"))

        window_id = self.arrangement_canvas.create_window((0, 0), window=self.arrangement_frame, anchor="nw")
        self.arrangement_canvas.bind('<Configure>', on_canvas_resize)

        arrangement_scrollbar = ttk.Scrollbar(self.control_frame, orient="vertical", command=self.arrangement_canvas.yview)
        arrangement_scrollbar.grid(row=row_num, column=1, sticky='ns')
        self.arrangement_canvas.config(yscrollcommand=arrangement_scrollbar.set)
        
        row_num += 1
        
        # F. 收入统计栏
        income_group = ttk.LabelFrame(self.control_frame, text="💰 当月收入统计", padding=15, style='TLabelframe')
        income_group.grid(row=row_num, column=0, sticky=tk.W+tk.E, pady=(15, 0))
        row_num += 1
        
        income_group.grid_columnconfigure(1, weight=1) 
        
        ttk.Label(income_group, text="课时费用(元/H):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        tk.Spinbox(income_group, from_=0.0, to=1000.0, increment=10.0, textvariable=self.session_cost, width=5).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        ttk.Button(income_group, text="计算当月收入", command=self.calculate_monthly_income, width=15, style='TButton').grid(row=0, column=2, sticky=tk.W+tk.E, padx=10, pady=5)
        
        ttk.Label(income_group, text="当月总课时:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Label(income_group, textvariable=self.monthly_sessions_count).grid(row=1, column=1, columnspan=2, sticky=tk.W, padx=5, pady=5)
        ttk.Label(income_group, text="小时").grid(row=1, column=3, sticky=tk.W)

        ttk.Label(income_group, text="当月总收入:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        
        # 修复：保存引用以便在 apply_theme 中刷新颜色
        self.monthly_income_label = ttk.Label(income_group, 
                                              textvariable=self.monthly_income, 
                                              font=('Microsoft YaHei', 10, 'bold'), 
                                              foreground=self.COLOR_ACCENT,
                                              background=self.COLOR_PRIMARY_BG)
        self.monthly_income_label.grid(row=2, column=1, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(income_group, text="元").grid(row=2, column=3, sticky=tk.W)

        # 4. 绘制右侧日历和详情
        self.setup_calendar_view(self.display_frame)


    # --- 收入统计逻辑 (保持不变) ---
    def calculate_monthly_income(self):
        """计算当前日历视图月份的总课时和总收入"""
        try:
            year = self.view_year.get()
            month = self.view_month.get()
            cost_per_hour = self.session_cost.get()
            
            if cost_per_hour <= 0:
                messagebox.showwarning("警告", "课时费用必须大于零才能计算收入。", parent=self.master)
                return

            total_duration_hours = self.db.get_monthly_total_duration(year, month)
            
            total_income = total_duration_hours * cost_per_hour
            
            self.monthly_sessions_count.set(f"{total_duration_hours:.2f}")
            self.monthly_income.set(f"{total_income:.2f}")

            messagebox.showinfo("统计完成", 
                                f"当前视图 ({year}年{month}月) 总课时: {total_duration_hours:.2f} 小时\n"
                                f"总收入（按 {cost_per_hour:.2f} 元/小时计算）: {total_income:.2f} 元", 
                                parent=self.master)

        except Exception as e:
            messagebox.showerror("计算错误", f"计算收入时发生错误: {e}", parent=self.master)

    # --- 左侧排课管理列表逻辑 (调整背景色) ---
    def update_arrangement_list(self):
        """刷新左侧的排课批次管理列表"""
        for widget in self.arrangement_frame.winfo_children():
            widget.destroy()
            
        arrangements = self.db.get_all_arrangements()
        
        list_bg = self.COLOR_PRIMARY_BG 
        if not arrangements:
            ttk.Label(self.arrangement_frame, text="暂无排课批次。", foreground='gray', background=list_bg).pack(fill=tk.X, padx=5, pady=5)
        else:
            for i, (arr_id, person, total_sessions, start_dt_str) in enumerate(arrangements):
                arr_frame = ttk.Frame(self.arrangement_frame, padding=5, style='TFrame')
                arr_frame.pack(fill=tk.X, pady=4, padx=5)

                start_date_only = start_dt_str.split(' ')[0]
                display_text = f"[{i+1}] {person} ({total_sessions}H) - 始于 {start_date_only}"
                
                # 修复：确保 Label 的背景色正确
                ttk.Label(arr_frame, text=display_text, anchor=tk.W, background=list_bg).pack(side=tk.LEFT, fill=tk.X, expand=True)
                
                ttk.Button(arr_frame, 
                           text="删除", 
                           width=6, 
                           command=lambda id=arr_id: self.delete_arrangement_action(id),
                           style='TButton').pack(side=tk.RIGHT, padx=(10, 0))
        
        if self.arrangement_frame.winfo_exists() and self.arrangement_canvas:
            # 确保 Canvas 的背景色也更新
            self.arrangement_canvas.config(background=list_bg)
            self.arrangement_frame.update_idletasks()
            self.arrangement_canvas.configure(scrollregion=self.arrangement_canvas.bbox("all"))

    def delete_arrangement_action(self, arrangement_id):
        """处理删除特定排课批次的请求"""
        
        if not messagebox.askyesno("确认删除", "您确定要删除此排课批次及其所有课程吗？", parent=self.master):
            return
            
        try:
            schedules_deleted, arrangements_deleted_count = self.db.delete_arrangement_by_id(arrangement_id) 
            
            if schedules_deleted > 0 or arrangements_deleted_count > 0:
                messagebox.showinfo("删除成功", f"成功删除了该批次中 {schedules_deleted} 条课程记录和 {arrangements_deleted_count} 条批次元数据。", parent=self.master)

            self.refresh_calendar_view()
            self.update_schedule_detail(self.current_selected_date.get())
            self.update_arrangement_list()

        except Exception as e:
            messagebox.showerror("程序错误", f"删除排课批次时发生错误: {e}", parent=self.master)

    # --- 右侧日历和详情逻辑 (调整颜色依赖主题) ---

    def setup_calendar_view(self, parent_frame):
        """设置日历显示框架"""
        
        nav_frame = ttk.Frame(parent_frame, style='TFrame')
        nav_frame.grid(row=0, column=0, sticky=tk.N+tk.W+tk.E, pady=(0, 10))
        nav_frame.grid_columnconfigure(1, weight=1) 

        ttk.Button(nav_frame, text="<", command=lambda: self.change_view_month(-1), width=5, style='TButton').grid(row=0, column=0, padx=5)
        self.month_label = ttk.Label(nav_frame, text="", style='Calendar.TLabel')
        self.month_label.grid(row=0, column=1, sticky=tk.N+tk.S)
        ttk.Button(nav_frame, text=">", command=lambda: self.change_view_month(1), width=5, style='TButton').grid(row=0, column=2, padx=5)

        self.calendar_frame = ttk.Frame(parent_frame, padding=0, borderwidth=1, relief=tk.SUNKEN) 
        self.calendar_frame.grid(row=1, column=0, sticky=tk.N+tk.S+tk.W+tk.E)

        detail_frame = ttk.LabelFrame(parent_frame, text="📅 排课详情", padding=10, style='TLabelframe')
        detail_frame.grid(row=2, column=0, sticky=tk.W+tk.E, pady=(15, 0))

        ttk.Label(detail_frame, textvariable=self.schedule_detail_text, justify=tk.LEFT, wraplength=400, font=self.COLOR_DETAIL_FONT, background=self.style.lookup('TLabelframe', 'background')).pack(fill=tk.BOTH, expand=True)

    def change_view_month(self, delta):
        """切换日历视图的月份"""
        current_year = self.view_year.get()
        current_month = self.view_month.get()

        new_month = current_month + delta
        new_year = current_year

        if new_month > 12:
            new_month = 1
            new_year += 1
        elif new_month < 1:
            new_month = 12
            new_year -= 1

        self.view_year.set(new_year)
        self.view_month.set(new_month)
        self.refresh_calendar_view()
        self.monthly_sessions_count.set(f"{0.0:.2f}")
        self.monthly_income.set(f"{0.0:.2f}")


    def refresh_calendar_view(self):
        """根据当前的 view_month 和数据库数据重新绘制日历"""
        
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        self.calendar_buttons = {} 

        current_year = self.view_year.get()
        current_month = self.view_month.get()
        
        # 刷新月份标签颜色
        self.month_label.config(text=f"{current_year} 年 {current_month} 月", foreground=self.COLOR_ACCENT, background=self.COLOR_PRIMARY_BG)
        
        scheduled_data = self.db.get_schedules_in_month(current_year, current_month)

        # 绘制星期标题 (Row 0)
        day_names_short = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        for i, day_name in enumerate(day_names_short):
            label = ttk.Label(self.calendar_frame, text=day_name, anchor=tk.CENTER, padding=5, font=('Microsoft YaHei', 10, 'bold'), background=self.COLOR_CALENDAR_BG)
            if i >= 5:
                label.config(foreground=self.COLOR_ACCENT) 
            label.grid(row=0, column=i, sticky="nsew")

        for i in range(7):
             self.calendar_frame.grid_columnconfigure(i, weight=1) 
        for r in range(1, 7): 
             self.calendar_frame.grid_rowconfigure(r, weight=1) 
            
        # 绘制日期按钮
        first_day_weekday, num_days = monthrange(current_year, current_month)
        current_row = 1
        current_col = first_day_weekday 
        
        for day in range(1, num_days + 1):
            date_obj = date(current_year, current_month, day)
            date_str = date_obj.strftime("%Y-%m-%d")
            
            has_schedule = date_str in scheduled_data
            is_selected = date_str == self.current_selected_date.get()
            
            date_line = f" {day} " 
            
            schedule_lines = []
            if has_schedule:
                max_schedule_lines = self.CALENDAR_CELL_HEIGHT - 1 
                
                for person, start_time, _ in scheduled_data[date_str]:
                    person_short = person[:3] 
                    time_short = start_time[:5] 
                    schedule_lines.append(f"{person_short}{time_short}")
                
                if len(schedule_lines) > max_schedule_lines:
                     schedule_lines = schedule_lines[:max_schedule_lines]
                     schedule_lines.append("...") 
            
            button_text = date_line + "\n" + "\n".join(schedule_lines)
            
            # 确定按钮颜色
            bg_color = self.COLOR_NORMAL
            fg_color = 'black'
            
            if current_col >= 5: 
                bg_color = self.COLOR_WEEKEND_BG
                fg_color = 'black' 

            if is_selected:
                bg_color = self.COLOR_SELECTED
                fg_color = 'white' 

            # 创建 tk.Button
            btn = tk.Button(self.calendar_frame, 
                             text=button_text, 
                             bg=bg_color,
                             fg=fg_color,
                             activebackground=bg_color,
                             relief=tk.RAISED,        
                             borderwidth=1,           
                             font=self.COLOR_SCHEDULE_FONT, 
                             anchor=tk.NW,         
                             justify=tk.LEFT,      
                             width=self.CALENDAR_CELL_WIDTH,  
                             height=self.CALENDAR_CELL_HEIGHT, 
                             padx=1, pady=1,       
                             command=lambda d=date_str: self.date_click(d))
            
            btn.grid(row=current_row, column=current_col, sticky="nsew")
            self.calendar_buttons[date_str] = btn
            
            current_col += 1
            if current_col > 6:
                current_col = 0
                current_row += 1
                
        # 填充空白单元格
        while current_row <= 6:
            while current_col < 7:
                empty_cell = tk.Label(self.calendar_frame, 
                                      bg=self.COLOR_CALENDAR_BG, 
                                      relief=tk.RAISED,
                                      borderwidth=1)
                empty_cell.grid(row=current_row, column=current_col, sticky="nsew")
                current_col += 1
            current_col = 0
            current_row += 1


    def date_click(self, date_str):
        """日历中点击某一日期后的处理"""
        
        prev_date_str = self.current_selected_date.get()
        
        if prev_date_str in self.calendar_buttons:
            prev_btn = self.calendar_buttons[prev_date_str]
            day_obj = datetime.strptime(prev_date_str, "%Y-%m-%d")
            
            # 恢复到非选中状态
            if day_obj.weekday() >= 5: 
                 bg_color = self.COLOR_WEEKEND_BG 
                 fg_color = 'black'
            else: 
                 bg_color = self.COLOR_NORMAL 
                 fg_color = 'black'
            
            prev_btn.config(bg=bg_color, fg=fg_color, activebackground=bg_color)
                 
        
        self.current_selected_date.set(date_str)
        if date_str in self.calendar_buttons:
            self.calendar_buttons[date_str].config(bg=self.COLOR_SELECTED, fg='white', activebackground=self.COLOR_SELECTED)

        self.update_schedule_detail(date_str)

    
    def update_schedule_detail(self, date_str):
        """从数据库读取并显示指定日期的排课详情"""
        detail = self.db.get_schedule_by_date(date_str)
        
        # 确保 Label 的背景色与 LabelFrame 的背景色一致
        # 这段代码依赖于控件的层级结构，这里做一次检查，确保刷新时不会报错
        if self.display_frame.winfo_children() and self.display_frame.winfo_children()[-1].winfo_children():
            detail_label = self.display_frame.winfo_children()[-1].winfo_children()[-1]
            detail_label.config(background=self.style.lookup('TLabelframe', 'background'))
        
        self.schedule_detail_text.set(f"选中日期: {date_str}\n\n{detail}")

    def check_conflict(self, new_start_dt, new_end_dt):
        """检查新的排课时间是否与数据库中已有的记录冲突"""
        existing_schedules = self.db.get_all_schedules()
        
        for start_dt_str, end_dt_str in existing_schedules:
            existing_start = datetime.strptime(start_dt_str, "%Y-%m-%d %H:%M")
            existing_end = datetime.strptime(end_dt_str, "%Y-%m-%d %H:%M")

            if new_start_dt < existing_end and new_end_dt > existing_start:
                conflict_info = (
                    f"冲突课程: {existing_start.strftime('%Y-%m-%d %H:%M')} "
                    f"至 {existing_end.strftime('%H:%M')}"
                )
                return True, conflict_info
        
        return False, None


    def write_to_database(self):
        """计算排课块数，并写入 SQLite 数据库"""
        
        try:
            duration_hours = self.duration_hours.get() 
            total_sessions = self.total_sessions.get() 

            if duration_hours <= 0 or total_sessions <= 0:
                messagebox.showwarning("警告", "持续时间和总节数必须大于零。", parent=self.master)
                return
            
            arrangement_id = datetime.now().strftime("ARR-%Y%m%d%H%M%S")
            required_blocks = math.ceil(total_sessions / duration_hours)

            selected_weekdays = []
            day_names_map = {"星期一": 0, "星期二": 1, "星期三": 2, "星期四": 3, "星期五": 4, "星期六": 5, "星期日": 6}
            for day_name, var in self.weekday_vars.items():
                if var.get():
                    selected_weekdays.append(day_names_map[day_name])
            
            if not selected_weekdays:
                messagebox.showwarning("警告", "请至少选择一个循环周期（星期几）。", parent=self.master)
                return
            
            start_dt_date_only = date(self.start_year.get(), self.start_month.get(), self.start_day.get())
            start_dt = datetime(start_dt_date_only.year, 
                                start_dt_date_only.month, 
                                start_dt_date_only.day, 
                                self.start_hour_default.get(), 
                                self.start_minute_default.get()) 
            
            person = self.person.get()
            location = self.location.get()

            current_dt = start_dt
            scheduled_blocks = 0
            successful_writes = 0
            MAX_ITERATIONS = 365 * 5 
            iteration_count = 0
            
            temp_schedule_data = []
            conflict_found = False
            
            while scheduled_blocks < required_blocks and iteration_count < MAX_ITERATIONS:
                iteration_count += 1
                
                if current_dt.weekday() in selected_weekdays and current_dt.date() >= start_dt_date_only:
                    
                    end_dt = current_dt + timedelta(hours=duration_hours)
                    
                    # --- 冲突检测 ---
                    is_conflict, conflict_info = self.check_conflict(current_dt, end_dt)
                    if is_conflict:
                        conflict_found = True
                        messagebox.showerror(
                            "排课冲突！排课失败。",
                            f"无法排入课程：{current_dt.strftime('%Y-%m-%d %H:%M')} 至 {end_dt.strftime('%H:%M')}\n"
                            f"原因：与已有课程冲突。\n"
                            f"{conflict_info}",
                            parent=self.master
                        )
                        break
                    # --- 冲突检测结束 ---

                    data = (
                        arrangement_id, 
                        current_dt.strftime("%Y-%m-%d"), 
                        person, 
                        location, 
                        current_dt.strftime("%H:%M"), 
                        end_dt.strftime("%H:%M"),
                        current_dt.strftime("%Y-%m-%d %H:%M"), 
                        end_dt.strftime("%Y-%m-%d %H:%M")       
                    )

                    temp_schedule_data.append(data)
                    scheduled_blocks += 1

                current_dt += timedelta(days=1)
                
                if iteration_count >= MAX_ITERATIONS:
                    messagebox.showerror("错误", "排程循环超过最大迭代次数（5年），请检查起始日期。", parent=self.master)
                    break
            
            # 3. 如果没有冲突且成功计算了所有课程，则写入数据库
            if not conflict_found and scheduled_blocks == required_blocks:
                
                # 3a. 插入批次元数据 (确保成功后才添加)
                self.db.insert_arrangement_metadata(arrangement_id, person, location, duration_hours, total_sessions, start_dt)
                
                # 3b. 批量写入课程记录
                for data in temp_schedule_data:
                    self.db.insert_schedule(data)
                    successful_writes += 1
                
                messagebox.showinfo("成功", f"任务完成！成功排入了所有 {successful_writes} 节课（总计 {total_sessions} 小时）。", parent=self.master)
            
            elif not conflict_found and scheduled_blocks > 0:
                 messagebox.showwarning("排课未完成", f"未能找到足够的时间排完所有 {required_blocks} 节课，仅找到 {scheduled_blocks} 节课。请检查。", parent=self.master)

            elif not conflict_found and scheduled_blocks == 0:
                 messagebox.showwarning("失败", f"未能排入任何课程。请检查起始日期和所选星期是否正确。", parent=self.master)


            # 4. 刷新所有依赖数据的视图（无论是否写入，都需要刷新）
            self.refresh_calendar_view()
            self.update_schedule_detail(self.current_selected_date.get())
            self.update_arrangement_list() 
            

        except ValueError as e:
            messagebox.showerror("输入错误", f"输入值无效。\n错误信息: {e}", parent=self.master)
        except Exception as e:
            messagebox.showerror("程序错误", f"排课时发生错误: {e}", parent=self.master)


    def clear_all_schedules(self):
        """清除数据库中所有排课数据和批次元数据"""
        
        if not messagebox.askyesno("确认清除", "您确定要清除数据库中所有排课信息（包括所有批次记录）吗？此操作不可撤销。", parent=self.master):
            return
        
        try:
            cleared_count = self.db.clear_all_data()
            self.refresh_calendar_view() 
            self.update_schedule_detail(self.current_selected_date.get())
            self.update_arrangement_list() 
            self.monthly_sessions_count.set(f"{0.0:.2f}")
            self.monthly_income.set(f"{0.0:.2f}")
            messagebox.showinfo("成功", f"清除完成！已清除了 {cleared_count} 条数据。", parent=self.master)

        except Exception as e:
            messagebox.showerror("程序错误", f"清除数据时发生错误: {e}", parent=self.master)


# --- 主程序入口 ---
if __name__ == "__main__":
    
    # 启用 DPI 感知
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass 

    try:
        root = tk.Tk()
        app = DBSchedulerApp(root)
        root.mainloop()

    except Exception as e:
        print("\n-------------------------------------------------------")
        print(f"致命错误：应用程序启动或运行失败。")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {e}")
        print("-------------------------------------------------------")
        sys.exit(1)