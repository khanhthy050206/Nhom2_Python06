"""Giao diện Tkinter cho hệ thống quản lý đặt bàn (thiết kế nhiều màu, logic giữ nguyên)."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import date, timedelta
from config import APP_NAME, WINDOW_SIZE, MIN_WINDOW_SIZE, FONT_FAMILY, COLORS
from services import AuthService, RestaurantService
from widgets import TableMapCanvas, DateEntry, GradientBar, StatCard, _round_rect, lerp_color


# Màu nhạt/đậm cho từng trạng thái phiếu (tô màu dòng trên Treeview).
STATUS_TAG_STYLES = {
    "Đã xác nhận": (COLORS["primary_soft"], "#4338CA"),
    "Đã đến": (COLORS["purple_soft"], "#6D28D9"),
    "Đang phục vụ": (COLORS["warn_soft"], "#B45309"),
    "Hoàn thành": (COLORS["success_soft"], "#047857"),
    "Đã hủy": (COLORS["gray_soft"], "#64748B"),
    "Vắng mặt": (COLORS["danger_soft"], "#BE123C"),
}

# Dải màu gradient dùng chung
GRAD_MAIN = [COLORS["grad_a"], COLORS["grad_b"], COLORS["grad_c"]]

# Danh sách mục điều hướng: (tên hiển thị, biểu tượng, màu nhấn)
NAV_ITEMS = [
    ("Tổng quan", "◈", COLORS["sky"]),
    ("Đặt bàn", "▤", COLORS["blue"]),
    ("Sơ đồ bàn", "▦", COLORS["teal"]),
    ("Khách hàng", "☺", COLORS["pink"]),
    ("Thống kê", "◔", COLORS["amber"]),
]


class RestaurantApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*MIN_WINDOW_SIZE)
        self.root.configure(bg=COLORS["bg"])
        self.auth = AuthService()
        self.service = RestaurantService()
        self.user = None
        self.selected_reservation = None
        self.nav_rows = []
        self._style()
        self.show_login()

    # ------------------------------------------------------------------
    # Style
    # ------------------------------------------------------------------
    def _button_style(self, style, name, bg, active, fg="white", disabled="#C9CCEB", pad=(14, 8), bold=True):
        weight = "bold" if bold else "normal"
        style.configure(name, padding=pad, font=(FONT_FAMILY, 10, weight), relief="flat",
                        background=bg, foreground=fg, borderwidth=0, focuscolor=bg)
        style.map(name, background=[("active", active), ("disabled", disabled)],
                  foreground=[("disabled", "#FFFFFF")])

    def _style(self):
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure(".", font=(FONT_FAMILY, 10), background=COLORS["bg"], foreground=COLORS["text"])
        style.configure("Treeview", rowheight=32, font=(FONT_FAMILY, 10), background=COLORS["white"],
                        fieldbackground=COLORS["white"], bordercolor=COLORS["border"], relief="flat", borderwidth=0)
        style.configure("Treeview.Heading", font=(FONT_FAMILY, 9, "bold"), background=COLORS["head_bg"],
                        foreground=COLORS["primary_dark"], bordercolor=COLORS["head_bg"], relief="flat", padding=(10, 8))
        style.map("Treeview", background=[("selected", COLORS["select"])],
                  foreground=[("selected", COLORS["navy"])], fieldbackground=[("selected", COLORS["select"])])
        style.map("Treeview.Heading", background=[("active", COLORS["select"])])
        # Notebook: ẩn tab mặc định, điều hướng bằng thanh bên trái.
        style.layout("Hidden.TNotebook.Tab", [])
        style.configure("Hidden.TNotebook", background=COLORS["bg"], borderwidth=0, tabmargins=0, padding=0)
        style.configure("TNotebook", background=COLORS["bg"], borderwidth=0, tabmargins=(6, 9, 6, 0))
        style.configure("TNotebook.Tab", padding=(18, 10), font=(FONT_FAMILY, 10, "bold"),
                        background=COLORS["gray_soft"], foreground=COLORS["muted"], borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", COLORS["white"]), ("active", COLORS["white"])],
                  foreground=[("selected", COLORS["blue"]), ("active", COLORS["navy"])])
        # Nút bấm nhiều màu
        style.configure("TButton", padding=(12, 7), font=(FONT_FAMILY, 10), relief="flat", borderwidth=1,
                        background=COLORS["white"], foreground=COLORS["text"], bordercolor="#CBD0EE", focuscolor=COLORS["white"])
        style.map("TButton", background=[("active", COLORS["primary_soft"]), ("disabled", COLORS["gray_soft"])],
                  foreground=[("disabled", "#9AA0C3")], bordercolor=[("active", COLORS["blue"])])
        self._button_style(style, "Accent.TButton", COLORS["blue"], COLORS["primary_dark"], disabled="#B8BCF5")
        self._button_style(style, "Success.TButton", COLORS["green"], "#059669", pad=(12, 7))
        self._button_style(style, "Warning.TButton", COLORS["orange"], "#D97706", pad=(12, 7))
        self._button_style(style, "Info.TButton", COLORS["sky"], "#0284C7", pad=(12, 7))
        self._button_style(style, "Teal.TButton", COLORS["teal"], "#0D9488", pad=(12, 7))
        self._button_style(style, "Danger.TButton", COLORS["red"], "#E11D48", pad=(12, 7))
        self._button_style(style, "Ghost.TButton", COLORS["primary_soft"], COLORS["select"], fg=COLORS["primary_dark"],
                           pad=(12, 7), disabled=COLORS["gray_soft"])
        style.configure("TEntry", fieldbackground=COLORS["white"], background=COLORS["white"],
                        bordercolor="#CBD0EE", lightcolor="#CBD0EE", darkcolor="#CBD0EE", insertcolor=COLORS["text"],
                        padding=(8, 6), relief="flat")
        style.map("TEntry", bordercolor=[("focus", COLORS["blue"]), ("!focus", "#CBD0EE")],
                  lightcolor=[("focus", COLORS["blue"])], darkcolor=[("focus", COLORS["blue"])])
        style.configure("TCombobox", fieldbackground=COLORS["white"], background=COLORS["white"],
                        bordercolor="#CBD0EE", arrowcolor=COLORS["blue"], padding=(6, 5), relief="flat")
        style.map("TCombobox", fieldbackground=[("readonly", COLORS["white"])],
                  bordercolor=[("focus", COLORS["blue"])])
        style.configure("Vertical.TScrollbar", background=COLORS["primary_soft"], troughcolor=COLORS["bg"],
                        bordercolor=COLORS["white"], arrowcolor=COLORS["blue"], relief="flat")
        style.map("Vertical.TScrollbar", background=[("active", COLORS["select"])])
        # Danh sách xổ xuống của Combobox
        self.root.option_add("*TCombobox*Listbox.selectBackground", COLORS["blue"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", "white")
        self.root.option_add("*TCombobox*Listbox.font", (FONT_FAMILY, 10))

    def _clear(self):
        for child in self.root.winfo_children(): child.destroy()

    # ------------------------------------------------------------------
    # Thành phần giao diện dùng chung
    # ------------------------------------------------------------------
    def _dialog_header(self, win, title, subtitle=""):
        def paint(canvas, w, h):
            canvas.create_oval(w - 110, -50, w + 20, 80, fill=lerp_color(COLORS["grad_c"], "#FFFFFF", 0.2), outline="")
            canvas.create_oval(w - 60, 20, w + 30, 110, fill=lerp_color(COLORS["grad_b"], "#FFFFFF", 0.25), outline="")
            canvas.create_text(22, h / 2 - (8 if subtitle else 0), text=title, anchor="w", fill="white", font=(FONT_FAMILY, 13, "bold"))
            if subtitle:
                canvas.create_text(22, h / 2 + 13, text=subtitle, anchor="w", fill="#E8E9FF", font=(FONT_FAMILY, 9))
        bar = GradientBar(win, GRAD_MAIN, height=58, painter=paint, bg=COLORS["blue"])
        bar.pack(fill="x")
        return bar

    def _panel(self, parent, title=None, accent=None, **pack_opts):
        """Thẻ trắng có viền, tiêu đề kèm chấm màu."""
        panel = tk.Frame(parent, bg="white", padx=14, pady=12, highlightbackground=COLORS["border"], highlightthickness=1)
        if pack_opts is not None: panel.pack(**pack_opts)
        if title:
            head = tk.Frame(panel, bg="white"); head.pack(fill="x", pady=(0, 2))
            tk.Frame(head, bg=accent or COLORS["blue"], width=5, height=18).pack(side="left", padx=(0, 8))
            tk.Label(head, text=title, bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 11, "bold")).pack(side="left")
        return panel

    def _section(self, parent, title, subtitle="", accent=None):
        frame = tk.Frame(parent, bg=COLORS["bg"]); frame.pack(fill="x", pady=(0, 12))
        row = tk.Frame(frame, bg=COLORS["bg"]); row.pack(anchor="w")
        tk.Frame(row, bg=accent or COLORS["blue"], width=6, height=28).pack(side="left", padx=(0, 10))
        tk.Label(row, text=title, bg=COLORS["bg"], fg=COLORS["navy"], font=(FONT_FAMILY, 16, "bold")).pack(side="left")
        if subtitle: tk.Label(frame, text=subtitle, bg=COLORS["bg"], fg=COLORS["muted"], font=(FONT_FAMILY, 9)).pack(anchor="w", pady=(4, 0), padx=(16, 0))

    def _tree(self, parent, columns, striped=True, status_tags=False):
        wrap = tk.Frame(parent, bg=COLORS["white"]); wrap.pack(fill="both", expand=True, pady=(8, 0))
        names = [c[0] for c in columns]
        tree = ttk.Treeview(wrap, columns=names, show="headings", selectmode="browse")
        for key, title, width in columns: tree.heading(key, text=title); tree.column(key, width=width, minwidth=60, anchor="w", stretch=False)
        if striped: tree.tag_configure("alt", background=COLORS["row_alt"])
        if status_tags:
            for status, (bg, fg) in STATUS_TAG_STYLES.items(): tree.tag_configure(status, background=bg, foreground=fg)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview); tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        return tree

    # ------------------------------------------------------------------
    # Đăng nhập / đăng ký
    # ------------------------------------------------------------------
    def show_login(self):
        self._clear()
        shell = tk.Frame(self.root, bg=COLORS["bg"]); shell.pack(fill="both", expand=True)

        def paint_brand(canvas, w, h):
            canvas.create_oval(-90, -90, 190, 190, fill=lerp_color(COLORS["grad_a"], "#FFFFFF", 0.14), outline="")
            canvas.create_oval(w - 190, h - 210, w + 90, h + 70, fill=lerp_color(COLORS["grad_c"], "#FFFFFF", 0.16), outline="")
            canvas.create_oval(w - 120, 60, w - 40, 140, fill=lerp_color(COLORS["grad_b"], "#FFFFFF", 0.2), outline="")
            cy = h / 2
            canvas.create_oval(48, cy - 168, 112, cy - 104, fill="white", outline="")
            canvas.create_text(80, cy - 136, text="RM", fill=COLORS["blue"], font=(FONT_FAMILY, 17, "bold"))
            canvas.create_text(48, cy - 80, text="RESTAURANT", anchor="w", fill="white", font=(FONT_FAMILY, 28, "bold"))
            canvas.create_text(48, cy - 42, text="Hệ thống quản lý đặt bàn nhà hàng", anchor="w", fill="#EDEBFF", font=(FONT_FAMILY, 11))
            perks = [("✦", "Đặt bàn nhanh, tự động kiểm tra trùng lịch"),
                     ("✦", "Sơ đồ bàn trực quan, kéo thả vị trí"),
                     ("✦", "Thống kê, xuất CSV và sao lưu dữ liệu")]
            for i, (mark, text) in enumerate(perks):
                y = cy + 20 + i * 42
                canvas.create_oval(48, y - 13, 74, y + 13, fill=lerp_color(COLORS["grad_c"], "#FFFFFF", 0.25), outline="")
                canvas.create_text(61, y, text=mark, fill="white", font=(FONT_FAMILY, 10, "bold"))
                canvas.create_text(86, y, text=text, anchor="w", fill="white", font=(FONT_FAMILY, 10))

        brand = GradientBar(shell, [COLORS["grad_a"], COLORS["grad_b"], COLORS["grad_c"]], height=100, horizontal=False,
                            painter=paint_brand, width=470, bg=COLORS["blue"])
        brand.pack(side="left", fill="y")
        right = tk.Frame(shell, bg=COLORS["bg"]); right.pack(side="left", fill="both", expand=True)
        tk.Frame(right, bg=COLORS["pink"], height=6).pack(fill="x")
        panel = tk.Frame(right, bg="white", padx=40, pady=34, highlightbackground=COLORS["border"], highlightthickness=1)
        panel.place(relx=.5, rely=.5, anchor="center", width=410)
        tk.Label(panel, text="Chào mừng trở lại", bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 18, "bold")).pack(anchor="w")
        tk.Label(panel, text="Đăng nhập để bắt đầu quản lý đặt bàn", bg="white", fg=COLORS["muted"], font=(FONT_FAMILY, 10)).pack(anchor="w", pady=(4, 22))
        tk.Label(panel, text="Tên đăng nhập", bg="white", anchor="w", fg=COLORS["text"], font=(FONT_FAMILY, 9, "bold")).pack(fill="x")
        username = ttk.Entry(panel); username.pack(fill="x", ipady=3, pady=(5, 12)); username.insert(0, "admin")
        tk.Label(panel, text="Mật khẩu", bg="white", anchor="w", fg=COLORS["text"], font=(FONT_FAMILY, 9, "bold")).pack(fill="x")
        password = ttk.Entry(panel, show="●"); password.pack(fill="x", ipady=3, pady=(5, 18)); password.insert(0, "Admin@123")
        def login():
            try:
                self.user = self.auth.login(username.get(), password.get())
                self.show_main()
            except (ValueError, OSError) as exc: messagebox.showerror("Đăng nhập thất bại", str(exc))
        ttk.Button(panel, text="ĐĂNG NHẬP", style="Accent.TButton", command=login).pack(fill="x", ipady=3)
        ttk.Button(panel, text="Tạo tài khoản nhân viên", style="Ghost.TButton", command=self.register_dialog).pack(fill="x", pady=(10, 0), ipady=2)
        tk.Label(panel, text="Tài khoản mẫu: admin  |  Mật khẩu: Admin@123", bg="white", fg=COLORS["muted"], font=(FONT_FAMILY, 8)).pack(pady=(18, 0))
        password.bind("<Return>", lambda _e: login())

    def register_dialog(self):
        win = tk.Toplevel(self.root); win.title("Tạo tài khoản"); win.geometry("400x410"); win.transient(self.root); win.grab_set()
        win.configure(bg=COLORS["bg"])
        self._dialog_header(win, "Tạo tài khoản nhân viên", "Nhân viên mới sẽ có quyền hạn cơ bản")
        body = tk.Frame(win, bg=COLORS["bg"])
        fields = {}
        for label, key, secret in [("Tên đăng nhập", "username", False), ("Họ tên", "full_name", False), ("Mật khẩu", "password", True), ("Nhập lại mật khẩu", "confirm", True)]:
            tk.Label(body, text=label, bg=COLORS["bg"], anchor="w", fg=COLORS["text"], font=(FONT_FAMILY, 9, "bold")).pack(fill="x", pady=(8, 2))
            entry = ttk.Entry(body, show="●" if secret else ""); entry.pack(fill="x", ipady=3); fields[key] = entry
        def save():
            if fields["password"].get() != fields["confirm"].get():
                messagebox.showerror("Lỗi", "Mật khẩu nhập lại không khớp.", parent=win); return
            try:
                self.auth.register(fields["username"].get(), fields["full_name"].get(), fields["password"].get(), "staff")
                messagebox.showinfo("Thành công", "Đã tạo tài khoản nhân viên.", parent=win); win.destroy()
            except (ValueError, OSError) as exc: messagebox.showerror("Không thể tạo tài khoản", str(exc), parent=win)
        ttk.Button(win, text="TẠO TÀI KHOẢN", style="Accent.TButton", command=save).pack(side="bottom", pady=14, fill="x", padx=20, ipady=3)
        body.pack(fill="both", expand=True, padx=20, pady=12)

    # ------------------------------------------------------------------
    # Khung chính: thanh bên + tiêu đề gradient + nội dung
    # ------------------------------------------------------------------
    def show_main(self):
        self._clear()
        role_text = "Quản trị viên" if self.user.role == "admin" else "Nhân viên"
        full_name = self.user.full_name
        today_text = date.today().strftime("%d/%m/%Y")

        sidebar = tk.Frame(self.root, bg=COLORS["sidebar"], width=222); sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
        logo = tk.Canvas(sidebar, bg=COLORS["sidebar"], height=84, highlightthickness=0); logo.pack(fill="x")
        logo.create_oval(20, 20, 66, 66, fill=COLORS["pink"], outline="")
        logo.create_oval(26, 26, 60, 60, fill=COLORS["blue"], outline="")
        logo.create_text(43, 43, text="RM", fill="white", font=(FONT_FAMILY, 11, "bold"))
        logo.create_text(78, 35, text="Restaurant", anchor="w", fill="white", font=(FONT_FAMILY, 13, "bold"))
        logo.create_text(78, 54, text="Reservation Manager", anchor="w", fill=COLORS["sidebar_text"], font=(FONT_FAMILY, 8))
        tk.Label(sidebar, text="MENU CHÍNH", bg=COLORS["sidebar"], fg="#7C7FC0", font=(FONT_FAMILY, 8, "bold")).pack(anchor="w", padx=22, pady=(10, 6))
        self.nav_rows = []
        for index, (text, icon, accent) in enumerate(NAV_ITEMS):
            self.nav_rows.append(self._nav_item(sidebar, index, text, icon, accent))
        footer = tk.Frame(sidebar, bg=COLORS["sidebar"]); footer.pack(side="bottom", fill="x", padx=16, pady=16)
        card = tk.Frame(footer, bg=COLORS["sidebar_hover"], padx=12, pady=10); card.pack(fill="x")
        tk.Label(card, text="HÔM NAY", bg=COLORS["sidebar_hover"], fg="#9FA2E0", font=(FONT_FAMILY, 8, "bold")).pack(anchor="w")
        tk.Label(card, text=today_text, bg=COLORS["sidebar_hover"], fg="white", font=(FONT_FAMILY, 14, "bold")).pack(anchor="w")
        ttk.Button(footer, text="↩  Đăng xuất", style="Danger.TButton", command=self.logout).pack(fill="x", pady=(12, 0))

        content = tk.Frame(self.root, bg=COLORS["bg"]); content.pack(side="left", fill="both", expand=True)

        def paint_header(canvas, w, h):
            canvas.create_oval(w - 330, -80, w - 150, 100, fill=lerp_color(COLORS["grad_c"], "#FFFFFF", 0.14), outline="")
            canvas.create_oval(w - 220, 20, w - 130, 110, fill=lerp_color(COLORS["grad_b"], "#FFFFFF", 0.18), outline="")
            canvas.create_text(26, h / 2 - 11, text="Quản lý đặt bàn nhà hàng", anchor="w", fill="white", font=(FONT_FAMILY, 15, "bold"))
            canvas.create_text(26, h / 2 + 12, text="RESTAURANT MANAGEMENT SYSTEM", anchor="w", fill="#E3E4FF", font=(FONT_FAMILY, 8))
            chip_w = 250
            _round_rect(canvas, w - chip_w - 22, 13, w - 22, h - 13, r=16, fill="white", outline="")
            canvas.create_oval(w - chip_w - 14, 19, w - chip_w + 22, 55 if h >= 70 else h - 19, fill=COLORS["pink"], outline="")
            canvas.create_text(w - chip_w + 4, 37, text=full_name[:1].upper() if full_name else "?", fill="white", font=(FONT_FAMILY, 13, "bold"))
            canvas.create_text(w - chip_w + 34, 29, text=full_name, anchor="w", fill=COLORS["navy"], font=(FONT_FAMILY, 10, "bold"))
            canvas.create_text(w - chip_w + 34, 47, text=role_text, anchor="w", fill=COLORS["blue"], font=(FONT_FAMILY, 9))
        GradientBar(content, GRAD_MAIN, height=72, painter=paint_header, bg=COLORS["blue"]).pack(fill="x")

        self._build_menu()
        self.notebook = ttk.Notebook(content, style="Hidden.TNotebook"); self.notebook.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self._build_dashboard(); self._build_reservations(); self._build_tables(); self._build_customers(); self._build_statistics()
        self.notebook.bind("<<NotebookTabChanged>>", lambda _e: self._highlight_nav())
        self._highlight_nav()
        self.refresh_all()

    def _nav_item(self, parent, index, text, icon, accent):
        row = tk.Frame(parent, bg=COLORS["sidebar"], cursor="hand2"); row.pack(fill="x", padx=12, pady=2)
        bar = tk.Frame(row, bg=COLORS["sidebar"], width=4); bar.pack(side="left", fill="y")
        badge = tk.Label(row, text=icon, bg=COLORS["sidebar"], fg=accent, font=(FONT_FAMILY, 13, "bold"), width=2)
        badge.pack(side="left", padx=(8, 4), pady=9)
        label = tk.Label(row, text=text, bg=COLORS["sidebar"], fg=COLORS["sidebar_text"], font=(FONT_FAMILY, 11, "bold"), anchor="w")
        label.pack(side="left", fill="x", expand=True)
        item = {"row": row, "bar": bar, "badge": badge, "label": label, "accent": accent, "index": index}
        def go(_e=None): self.notebook.select(index)
        def enter(_e=None):
            if self.notebook.index(self.notebook.select()) != index: self._paint_nav(item, COLORS["sidebar_hover"], COLORS["sidebar"])
        def leave(_e=None):
            if self.notebook.index(self.notebook.select()) != index: self._paint_nav(item, COLORS["sidebar"], COLORS["sidebar"])
        for widget in (row, bar, badge, label):
            widget.bind("<Button-1>", go); widget.bind("<Enter>", enter); widget.bind("<Leave>", leave)
        return item

    def _paint_nav(self, item, bg, bar_color, active=False):
        item["row"].config(bg=bg); item["badge"].config(bg=bg, fg="white" if active else item["accent"])
        item["label"].config(bg=bg, fg="white" if active else COLORS["sidebar_text"]); item["bar"].config(bg=bar_color)

    def _highlight_nav(self):
        try: current = self.notebook.index(self.notebook.select())
        except tk.TclError: return
        for item in self.nav_rows:
            if item["index"] == current: self._paint_nav(item, COLORS["blue"], COLORS["pink"], active=True)
            else: self._paint_nav(item, COLORS["sidebar"], COLORS["sidebar"])

    def _build_menu(self):
        menu = tk.Menu(self.root); account = tk.Menu(menu, tearoff=0)
        account.add_command(label="Đổi mật khẩu", command=self.change_password)
        account.add_separator(); account.add_command(label="Đăng xuất", command=self.logout)
        menu.add_cascade(label="Tài khoản", menu=account)
        data = tk.Menu(menu, tearoff=0)
        if "backup" in self.user.permissions():
            data.add_command(label="Sao lưu dữ liệu", command=self.backup)
            data.add_command(label="Khôi phục file JSON gần nhất", command=self.restore)
        data.add_command(label="Nhập khách hàng từ API", command=self.import_api)
        data.add_command(label="Xuất báo cáo CSV", command=self.export_csv)
        menu.add_cascade(label="Dữ liệu", menu=data)
        menu.add_command(label="Giới thiệu", command=lambda: messagebox.showinfo(APP_NAME, "Đồ án Python OOP – Tkinter – JSON"))
        self.root.config(menu=menu)

    # ------------------------------------------------------------------
    # Các tab
    # ------------------------------------------------------------------
    def _build_dashboard(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=14); self.notebook.add(tab, text="  Tổng quan  ")
        self._section(tab, "Tổng quan nhà hàng", "Theo dõi nhanh tình hình đặt bàn và hoạt động hôm nay", accent=COLORS["sky"])
        cards = tk.Frame(tab, bg=COLORS["bg"]); cards.pack(fill="x", pady=(0, 12))
        self.dashboard_values = {}
        specs = [("total", "ĐẶT BÀN HÔM NAY", "▤", [COLORS["blue"], COLORS["purple"]]),
                 ("active", "PHIẾU HIỆU LỰC", "✔", [COLORS["green"], COLORS["teal"]]),
                 ("deposits", "TỔNG TIỀN CỌC", "₫", [COLORS["orange"], COLORS["coral"]]),
                 ("utilization", "TỶ LỆ SỬ DỤNG BÀN", "◕", [COLORS["pink"], COLORS["purple"]])]
        for pos, (key, title, icon, grad) in enumerate(specs):
            card = StatCard(cards, title, icon, grad, bg=COLORS["bg"])
            card.pack(side="left", fill="both", expand=True, padx=(0 if pos == 0 else 6, 0 if pos == len(specs) - 1 else 6))
            self.dashboard_values[key] = card
        lower = tk.Frame(tab, bg=COLORS["bg"]); lower.pack(fill="both", expand=True, pady=4)
        left = self._panel(lower, "Lịch đặt bàn hôm nay", COLORS["blue"], side="left", fill="both", expand=True, padx=(0, 8))
        self.today_tree = self._tree(left, [("code", "Mã đặt", 100), ("customer", "Khách hàng", 150), ("table", "Bàn", 70), ("time", "Giờ", 100), ("status", "Trạng thái", 120)], striped=False, status_tags=True)
        right = self._panel(lower, "Trạng thái bàn", COLORS["teal"], side="left", fill="both", expand=True, padx=(8, 0))
        self.mini_canvas = tk.Canvas(right, bg="white", height=280, highlightthickness=0); self.mini_canvas.pack(fill="both", expand=True)

    def _build_reservations(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=14); self.notebook.add(tab, text="  Đặt bàn  ")
        self._section(tab, "Quản lý đặt bàn", "Thêm mới, cập nhật, hủy và tìm kiếm phiếu đặt chỗ", accent=COLORS["blue"])
        bar = tk.Frame(tab, bg="white", padx=12, pady=10, highlightbackground=COLORS["border"], highlightthickness=1); bar.pack(fill="x", pady=(0, 10))
        self.search_var = tk.StringVar(); ttk.Entry(bar, textvariable=self.search_var, width=28).pack(side="left", padx=(0, 7))
        ttk.Button(bar, text="Tìm theo mã / tên / SĐT", style="Accent.TButton", command=self.refresh_reservations).pack(side="left")
        self.filter_date = tk.StringVar(); ttk.Entry(bar, textvariable=self.filter_date, width=13).pack(side="left", padx=(14, 5)); self.filter_date.set("")
        ttk.Button(bar, text="Lọc ngày (YYYY-MM-DD)", style="Info.TButton", command=self.refresh_reservations).pack(side="left")
        self.filter_status = tk.StringVar(value="Tất cả")
        ttk.Combobox(bar, textvariable=self.filter_status, values=["Tất cả", "Đã xác nhận", "Đã đến", "Đang phục vụ", "Hoàn thành", "Đã hủy", "Vắng mặt"], state="readonly", width=16).pack(side="left", padx=10)
        ttk.Button(bar, text="Lọc trạng thái", style="Teal.TButton", command=self.refresh_reservations).pack(side="left")
        panel = self._panel(tab, None, None, fill="both", expand=True)
        self.res_tree = self._tree(panel, [("id", "Mã đặt", 90), ("name", "Khách hàng", 145), ("phone", "Điện thoại", 105), ("table", "Bàn", 65), ("date", "Ngày", 95), ("time", "Thời gian", 105), ("guests", "Khách", 55), ("deposit", "Tiền cọc", 90), ("status", "Trạng thái", 110)], striped=False)
        for status, (bg, fg) in STATUS_TAG_STYLES.items(): self.res_tree.tag_configure(status, background=bg, foreground=fg)
        self.res_tree.bind("<<TreeviewSelect>>", self._select_reservation)
        buttons = tk.Frame(tab, bg=COLORS["bg"]); buttons.pack(fill="x", pady=10)
        ttk.Button(buttons, text="＋ Đặt bàn mới", style="Accent.TButton", command=self.reservation_dialog).pack(side="left", padx=(0, 7))
        ttk.Button(buttons, text="✎ Cập nhật", style="Info.TButton", command=self.edit_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="⇄ Chuyển bàn", style="Warning.TButton", command=self.transfer_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="✖ Hủy đặt bàn", style="Danger.TButton", command=self.cancel_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="✔ Cập nhật trạng thái", style="Success.TButton", command=self.status_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="↻ Làm mới", style="Ghost.TButton", command=self.refresh_reservations).pack(side="right")

    def _build_tables(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=14); self.notebook.add(tab, text="  Sơ đồ bàn  ")
        self._section(tab, "Sơ đồ bàn nhà hàng", "Kéo thả bàn để thay đổi vị trí. Màu đỏ biểu thị bàn đã có lịch hôm nay.", accent=COLORS["teal"])
        canvas_panel = tk.Frame(tab, bg="white", padx=10, pady=10, highlightbackground=COLORS["border"], highlightthickness=1); canvas_panel.pack(fill="both", expand=True)
        self.table_map = TableMapCanvas(canvas_panel, self.service, on_select=lambda _id: None, height=470)
        self.table_map.pack(fill="both", expand=True)
        actions = tk.Frame(tab, bg=COLORS["bg"]); actions.pack(fill="x", pady=10)
        table_add = ttk.Button(actions, text="＋ Thêm bàn", style="Accent.TButton", command=self.add_table_dialog)
        table_add.pack(side="left")
        table_delete = ttk.Button(actions, text="✖ Xóa bàn đang chọn", style="Danger.TButton", command=self.delete_table_dialog)
        table_delete.pack(side="left", padx=8)
        if "manage_tables" not in self.user.permissions():
            table_add.state(["disabled"]); table_delete.state(["disabled"])
        ttk.Button(actions, text="↻ Vẽ lại sơ đồ", style="Ghost.TButton", command=self.table_map.draw).pack(side="right")

    def _build_customers(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=14); self.notebook.add(tab, text="  Khách hàng  ")
        self._section(tab, "Danh sách khách hàng", "Thông tin khách được tự động cập nhật khi tạo phiếu đặt bàn", accent=COLORS["pink"])
        panel = self._panel(tab, None, None, fill="both", expand=True)
        self.customer_tree = self._tree(panel, [("id", "Mã khách", 100), ("name", "Họ tên", 200), ("phone", "Điện thoại", 140), ("email", "Email", 230), ("note", "Ghi chú", 250)])
        bar = tk.Frame(tab, bg=COLORS["bg"]); bar.pack(fill="x", pady=10)
        ttk.Button(bar, text="⇩ Nhập khách hàng mẫu từ API", style="Teal.TButton", command=self.import_api).pack(side="left")
        ttk.Button(bar, text="↻ Làm mới", style="Ghost.TButton", command=self.refresh_customers).pack(side="left", padx=8)

    def _build_statistics(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=14); self.notebook.add(tab, text="  Thống kê  ")
        self._section(tab, "Thống kê và báo cáo", "Tổng hợp tình hình đặt bàn và tỷ lệ sử dụng bàn", accent=COLORS["amber"])
        bar = tk.Frame(tab, bg=COLORS["bg"]); bar.pack(fill="x")
        ttk.Button(bar, text="Hôm nay", style="Accent.TButton",
                   command=lambda: self.refresh_statistics(period="today")).pack(side="left")
        ttk.Button(bar, text="Toàn bộ", style="Info.TButton",
                   command=lambda: self.refresh_statistics(period="all")).pack(side="left", padx=6)
        ttk.Button(bar, text="⇧ Xuất CSV", style="Success.TButton", command=self.export_csv).pack(side="right")

        # Bộ lọc thống kê theo khoảng thời gian người dùng tự chọn
        date_filter = tk.Frame(tab, bg=COLORS["bg"])
        date_filter.pack(fill="x", pady=(10, 2))
        tk.Label(date_filter, text="Từ ngày:", bg=COLORS["bg"], fg=COLORS["text"],
                 font=(FONT_FAMILY, 9, "bold")).pack(side="left", padx=(0, 6))
        self.stat_start_date = DateEntry(date_filter, value=date.today().isoformat(),
                                         bg=COLORS["bg"])
        self.stat_start_date.pack(side="left", padx=(0, 12), ipadx=2)
        tk.Label(date_filter, text="Đến ngày:", bg=COLORS["bg"], fg=COLORS["text"],
                 font=(FONT_FAMILY, 9, "bold")).pack(side="left", padx=(0, 6))
        self.stat_end_date = DateEntry(date_filter, value=date.today().isoformat(),
                                       bg=COLORS["bg"])
        self.stat_end_date.pack(side="left", padx=(0, 12), ipadx=2)
        ttk.Button(date_filter, text="Thống kê khoảng chọn", style="Accent.TButton",
                   command=lambda: self.refresh_statistics(period="custom")).pack(side="left")

        chips = tk.Frame(tab, bg=COLORS["bg"]); chips.pack(fill="x", pady=12)
        self.stat_chips = {}
        chip_specs = [("total", "Tổng phiếu", COLORS["blue"], COLORS["primary_soft"]),
                      ("active", "Phiếu hiệu lực", COLORS["green"], COLORS["success_soft"]),
                      ("cancelled", "Đã hủy", COLORS["red"], COLORS["danger_soft"]),
                      ("deposits", "Tổng tiền cọc (không tính phiếu hủy)", COLORS["orange"], COLORS["warn_soft"]),
                      ("utilization", "Tỷ lệ bàn có lịch", COLORS["purple"], COLORS["purple_soft"])]
        for pos, (key, title, accent, soft) in enumerate(chip_specs):
            chip = tk.Frame(chips, bg=soft, padx=14, pady=10, highlightbackground=lerp_color(accent, "#FFFFFF", 0.55), highlightthickness=1)
            chip.pack(side="left", fill="both", expand=True, padx=(0 if pos == 0 else 5, 0 if pos == len(chip_specs) - 1 else 5))
            tk.Frame(chip, bg=accent, height=3, width=34).pack(anchor="w", pady=(0, 6))
            tk.Label(chip, text=title, bg=soft, fg=COLORS["muted"], font=(FONT_FAMILY, 8, "bold"), wraplength=170, justify="left").pack(anchor="w")
            value = tk.Label(chip, text="—", bg=soft, fg=accent, font=(FONT_FAMILY, 15, "bold")); value.pack(anchor="w", pady=(4, 0))
            self.stat_chips[key] = value
        self.chart = tk.Canvas(tab, bg="white", height=310, highlightbackground=COLORS["border"], highlightthickness=1); self.chart.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Làm mới dữ liệu (logic giữ nguyên)
    # ------------------------------------------------------------------
    def refresh_all(self):
        self.refresh_dashboard(); self.refresh_reservations(); self.refresh_customers(); self.refresh_statistics(); self.table_map.draw()

    def refresh_dashboard(self):
        stats = self.service.statistics(date.today().isoformat())
        self.dashboard_values["total"].set_value(str(stats["total"]))
        self.dashboard_values["active"].set_value(str(stats["active"]))
        self.dashboard_values["deposits"].set_value(f"{stats['deposits']:,.0f} đ")
        self.dashboard_values["utilization"].set_value(f"{stats['utilization']}%")
        for item in self.today_tree.get_children(): self.today_tree.delete(item)
        for idx, r in enumerate(self.service.search_reservations(date=date.today().isoformat())):
            self.today_tree.insert("", "end", values=(r["reservation_id"], r["customer_name"], r["table_id"], f"{r['start_time']}–{r['end_time']}", r["status"]), tags=(r["status"],))
        self.mini_canvas.delete("all")
        tables = self.service.tables(); active = self.service.reservations()
        cw = max(420, self.mini_canvas.winfo_width())
        _round_rect(self.mini_canvas, cw - 250, 10, cw - 234, 24, r=6, fill=COLORS["success_soft"], outline=COLORS["green"], width=1)
        self.mini_canvas.create_text(cw - 228, 17, text="Chưa có lịch", anchor="w", fill=COLORS["muted"], font=(FONT_FAMILY, 8))
        _round_rect(self.mini_canvas, cw - 132, 10, cw - 116, 24, r=6, fill=COLORS["danger_soft"], outline=COLORS["red"], width=1)
        self.mini_canvas.create_text(cw - 110, 17, text="Đã có lịch hôm nay", anchor="w", fill=COLORS["muted"], font=(FONT_FAMILY, 8))
        for i, table in enumerate(tables):
            if not table.get("active", True): continue
            booked = any(r["table_id"] == table["table_id"] and r["booking_date"] == date.today().isoformat() and r["status"] in self.service.ACTIVE_STATUSES for r in active)
            col, row = i % 4, i // 4
            x, y = 18 + col * 110, 42 + row * 56
            fill = COLORS["danger_soft"] if booked else COLORS["success_soft"]
            outline = COLORS["red"] if booked else COLORS["green"]
            _round_rect(self.mini_canvas, x, y, x+88, y+44, r=10, fill=fill, outline=outline, width=1.5)
            self.mini_canvas.create_oval(x + 8, y + 8, x + 16, y + 16, fill=outline, outline="")
            self.mini_canvas.create_text(x+46, y+15, text=table["table_id"], font=(FONT_FAMILY, 9, "bold"), fill=outline)
            self.mini_canvas.create_text(x+44, y+32, text=f"{table['capacity']} chỗ", font=(FONT_FAMILY, 8), fill=COLORS["muted"])

    def refresh_reservations(self):
        for item in self.res_tree.get_children(): self.res_tree.delete(item)
        rows = self.service.search_reservations(self.search_var.get(), self.filter_date.get().strip(), self.filter_status.get())
        for r in rows:
            self.res_tree.insert("", "end", iid=r["reservation_id"], tags=(r["status"],),
                                 values=(r["reservation_id"], r["customer_name"], r["phone"], r["table_id"], r["booking_date"], f"{r['start_time']}–{r['end_time']}", r["guests"], f"{r['deposit']:,.0f}", r["status"]))

    def refresh_customers(self):
        for item in self.customer_tree.get_children(): self.customer_tree.delete(item)
        for idx, c in enumerate(self.service.customers()):
            tags = ("alt",) if idx % 2 else ()
            self.customer_tree.insert("", "end", tags=tags, values=(c["customer_id"], c["full_name"], c["phone"], c.get("email", ""), c.get("note", "")))

    def refresh_statistics(self, period="today", all_time=None):
        # Tương thích với các lời gọi cũ refresh_statistics(all_time=True/False).
        if all_time is not None:
            period = "all" if all_time else "today"

        today = date.today()
        if period == "week":
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
            stats = self.service.statistics_range(start_date.isoformat(), end_date.isoformat())
            period_label = f"TUẦN NÀY ({start_date:%d/%m} - {end_date:%d/%m/%Y})"
        elif period == "month":
            start_date = today.replace(day=1)
            if today.month == 12:
                next_month = today.replace(year=today.year + 1, month=1, day=1)
            else:
                next_month = today.replace(month=today.month + 1, day=1)
            end_date = next_month - timedelta(days=1)
            stats = self.service.statistics_range(start_date.isoformat(), end_date.isoformat())
            period_label = f"THÁNG {today.month:02d}/{today.year}"
        elif period == "all":
            stats = self.service.statistics()
            period_label = "TOÀN BỘ THỜI GIAN"
        elif period == "custom":
            try:
                start_date = date.fromisoformat(self.stat_start_date.get().strip())
                end_date = date.fromisoformat(self.stat_end_date.get().strip())
            except (ValueError, AttributeError):
                messagebox.showerror(
                    "Ngày không hợp lệ",
                    "Vui lòng chọn ngày theo định dạng YYYY-MM-DD."
                )
                return
            if start_date > end_date:
                messagebox.showerror(
                    "Khoảng thời gian không hợp lệ",
                    "Ngày bắt đầu không được lớn hơn ngày kết thúc."
                )
                return
            stats = self.service.statistics_range(
                start_date.isoformat(), end_date.isoformat()
            )
            period_label = (
                f"THỐNG KÊ TỪ {start_date:%d/%m/%Y} "
                f"ĐẾN {end_date:%d/%m/%Y}"
            )
        else:
            stats = self.service.statistics(today.isoformat())
            period_label = f"HÔM NAY ({today:%d/%m/%Y})"

        self.chart.delete("all")
        self.chart.create_text(16, 48, text=period_label, anchor="w",
                               fill=COLORS["muted"], font=(FONT_FAMILY, 9, "bold"))
        self.stat_chips["total"].config(text=str(stats["total"]))
        self.stat_chips["active"].config(text=str(stats["active"]))
        self.stat_chips["cancelled"].config(text=str(stats["cancelled"]))
        self.stat_chips["deposits"].config(text=f"{stats['deposits']:,.0f} VNĐ")
        self.stat_chips["utilization"].config(text=f"{stats['utilization']}%")
        counts = stats["by_status"] or {"Chưa có dữ liệu": 0}
        width = max(600, self.chart.winfo_width()); max_value = max(counts.values()) or 1
        _round_rect(self.chart, 16, 12, 270, 38, r=10, fill=COLORS["primary_soft"], outline="")
        self.chart.create_text(30, 25, text="SỐ LƯỢNG PHIẾU THEO TRẠNG THÁI", anchor="w", font=(FONT_FAMILY, 9, "bold"), fill=COLORS["primary_dark"])
        bar_colors = {"Đã xác nhận": COLORS["blue"], "Đã đến": COLORS["purple"], "Đang phục vụ": COLORS["orange"],
                      "Hoàn thành": COLORS["green"], "Đã hủy": COLORS["muted"], "Vắng mặt": COLORS["red"]}
        track_end = width - 100
        for i, (label, value) in enumerate(counts.items()):
            y = 82 + i * 43
            bar_color = bar_colors.get(label, COLORS["blue"])
            self.chart.create_oval(22, y + 6, 32, y + 16, fill=bar_color, outline="")
            self.chart.create_text(42, y+11, text=label, anchor="w", fill=COLORS["text"], font=(FONT_FAMILY, 9, "bold"))
            _round_rect(self.chart, 160, y, track_end, y+22, r=8, fill=COLORS["gray_soft"], outline="")
            bar_end = 160 + max(8, (width-260)*value/max_value)
            _round_rect(self.chart, 160, y, bar_end, y+22, r=8, fill=bar_color, outline="")
            self.chart.create_text(bar_end + 10, y+11, text=str(value), anchor="w", fill=bar_color, font=(FONT_FAMILY, 10, "bold"))

    def _select_reservation(self, _event=None):
        selection = self.res_tree.selection(); self.selected_reservation = selection[0] if selection else None

    # ------------------------------------------------------------------
    # Hộp thoại và thao tác (logic giữ nguyên)
    # ------------------------------------------------------------------
    def reservation_dialog(self, record=None):
        win = tk.Toplevel(self.root); win.title("Cập nhật đặt bàn" if record else "Tạo phiếu đặt bàn"); win.geometry("560x780"); win.minsize(520, 740); win.transient(self.root); win.grab_set()
        win.configure(bg=COLORS["bg"])
        self._dialog_header(win, "Cập nhật đặt bàn" if record else "Tạo phiếu đặt bàn", "Điền đầy đủ thông tin khách hàng và bàn")
        fields = {}
        values = record or {}
        # Lấy danh sách bàn đang hoạt động, kèm sức chứa để hiển thị
        tables = [t for t in self.service.tables() if t.get("active", True)]
        table_options = {
            f'{t["table_id"]} ({t["capacity"]} khách)': t["table_id"]
            for t in tables
        }
        table_ids = list(table_options.keys())
        form = tk.Frame(win, bg=COLORS["bg"], padx=22, pady=12)
        definitions = [("Họ tên khách hàng", "customer_name", ""), ("Số điện thoại", "phone", ""), ("Email", "email", ""),
                       ("Bàn", "table_id", table_ids[0] if table_ids else ""), ("Ngày (YYYY-MM-DD)", "booking_date", date.today().isoformat()),
                       ("Giờ bắt đầu (HH:MM)", "start_time", "18:00"), ("Giờ kết thúc (HH:MM)", "end_time", "20:00"),
                       ("Số khách", "guests", "2"), ("Tiền cọc (VNĐ)", "deposit", "0"), ("Ghi chú", "note", "")]
        for label, key, default in definitions:
            tk.Label(form, text=label, bg=COLORS["bg"], anchor="w", fg=COLORS["text"], font=(FONT_FAMILY, 9, "bold")).pack(fill="x", pady=(6, 1))
            initial = values.get(key, default)
            if key == "table_id":
                widget = ttk.Combobox(form, values=table_ids, state="readonly")
                # Khi sửa phiếu, tìm lựa chọn hiển thị tương ứng với mã bàn đã lưu
                display_value = next(
                    (label for label, table_id in table_options.items()
                     if table_id == initial),
                    table_ids[0] if table_ids else ""
                )
                widget.set(display_value)
            elif key == "booking_date":
                widget = DateEntry(form, value=str(initial), bg=COLORS["bg"])
            else:
                widget = ttk.Entry(form); widget.insert(0, str(initial))
            widget.pack(fill="x", ipady=2 if key == "booking_date" else 4); fields[key] = widget
        def save():
            data = {key: widget.get().strip() for key, widget in fields.items()}
            # Chỉ lưu mã bàn gốc (ví dụ B05), không lưu chuỗi hiển thị sức chứa
            selected_table = data.get("table_id", "")
            data["table_id"] = table_options.get(selected_table, selected_table)
            try:
                if record:
                    self.service.update_reservation(record["reservation_id"], **data)
                else: self.service.create_reservation(**data)
                win.destroy(); self.refresh_all(); messagebox.showinfo("Thành công", "Đã lưu thông tin đặt bàn.")
            except (ValueError, OSError, TypeError) as exc: messagebox.showerror("Không thể lưu", str(exc), parent=win)
        ttk.Button(win, text="HOÀN TẤT", style="Accent.TButton", command=save).pack(side="bottom", fill="x", padx=22, pady=14, ipady=6)
        form.pack(fill="both", expand=True)

    def edit_selected(self):
        if not self.selected_reservation: messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần cập nhật."); return
        record = next((r for r in self.service.reservations() if r["reservation_id"] == self.selected_reservation), None)
        if record: self.reservation_dialog(record)

    def transfer_selected(self):
        if not self.selected_reservation:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần chuyển bàn.")
            return

        record = next(
            (r for r in self.service.reservations()
             if r["reservation_id"] == self.selected_reservation),
            None
        )
        if not record:
            messagebox.showerror("Không tìm thấy", "Phiếu đặt bàn không còn tồn tại.")
            return

        # Chỉ hiển thị các bàn đang hoạt động, khác bàn hiện tại
        # và đủ sức chứa số khách của phiếu.
        guests = int(record.get("guests", 0))
        available_tables = [
            table for table in self.service.tables()
            if table.get("active", True)
            and table["table_id"] != record["table_id"]
            and int(table.get("capacity", 0)) >= guests
        ]
        if not available_tables:
            messagebox.showwarning(
                "Không có bàn phù hợp",
                "Không còn bàn nào khác đang hoạt động và đủ sức chứa số khách."
            )
            return

        table_options = {
            f'{table["table_id"]} ({table["capacity"]} khách)': table["table_id"]
            for table in available_tables
        }

        win = tk.Toplevel(self.root)
        win.title("Chuyển bàn")
        win.geometry("440x250")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=COLORS["bg"])

        self._dialog_header(
            win,
            "Chuyển bàn",
            f'Phiếu {record["reservation_id"]} - Bàn hiện tại: {record["table_id"]}'
        )

        body = tk.Frame(win, bg=COLORS["bg"], padx=24, pady=20)
        body.pack(fill="both", expand=True)
        tk.Label(
            body, text="Chọn bàn mới", bg=COLORS["bg"], fg=COLORS["text"],
            anchor="w", font=(FONT_FAMILY, 9, "bold")
        ).pack(fill="x", pady=(0, 6))

        table_var = tk.StringVar(value=next(iter(table_options)))
        combo = ttk.Combobox(
            body, textvariable=table_var, values=list(table_options.keys()),
            state="readonly", font=(FONT_FAMILY, 10)
        )
        combo.pack(fill="x", ipady=5)

        buttons = tk.Frame(body, bg=COLORS["bg"])
        buttons.pack(fill="x", pady=(22, 0))

        def confirm_transfer():
            selected_label = table_var.get()
            target = table_options.get(selected_label)
            if not target:
                messagebox.showwarning("Chưa chọn bàn", "Vui lòng chọn bàn mới.", parent=win)
                return
            try:
                self.service.update_reservation(
                    record["reservation_id"], table_id=target
                )
                win.destroy()
                self.refresh_all()
                messagebox.showinfo(
                    "Thành công",
                    f'Đã chuyển {record["reservation_id"]} sang bàn {target}.'
                )
            except (ValueError, OSError, TypeError) as exc:
                messagebox.showerror("Không thể chuyển bàn", str(exc), parent=win)

        ttk.Button(
            buttons, text="HỦY", style="Ghost.TButton", command=win.destroy
        ).pack(side="right", padx=(8, 0))
        ttk.Button(
            buttons, text="XÁC NHẬN CHUYỂN", style="Accent.TButton",
            command=confirm_transfer
        ).pack(side="right")

    def cancel_selected(self):
        if "delete_reservation" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được hủy phiếu đặt bàn."); return
        if not self.selected_reservation: messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần hủy."); return
        if messagebox.askyesno("Xác nhận hủy", f"Bạn có chắc muốn hủy {self.selected_reservation}?"):
            try: self.service.cancel_reservation(self.selected_reservation); self.refresh_all()
            except (ValueError, OSError) as exc: messagebox.showerror("Lỗi", str(exc))

    def status_selected(self):
        if not self.selected_reservation:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu đặt bàn cần cập nhật.")
            return

        record = next(
            (r for r in self.service.reservations()
             if r["reservation_id"] == self.selected_reservation),
            None
        )
        if not record:
            messagebox.showerror("Không tìm thấy", "Phiếu đặt bàn không còn tồn tại.")
            return

        # Cho phép người dùng chọn trạng thái bằng danh sách, không cần nhập tay.
        statuses = [
            "Đã xác nhận", "Đã đến", "Đang phục vụ",
            "Hoàn thành", "Đã hủy", "Vắng mặt"
        ]
        win = tk.Toplevel(self.root)
        win.title("Cập nhật trạng thái")
        win.geometry("420x230")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=COLORS["bg"])

        self._dialog_header(
            win,
            "Cập nhật trạng thái",
            f"Phiếu đặt bàn: {self.selected_reservation}"
        )

        body = tk.Frame(win, bg=COLORS["bg"], padx=24, pady=18)
        body.pack(fill="both", expand=True)
        tk.Label(
            body, text="Chọn trạng thái mới:", bg=COLORS["bg"],
            fg=COLORS["text"], anchor="w",
            font=(FONT_FAMILY, 10, "bold")
        ).pack(fill="x", pady=(0, 8))

        status_var = tk.StringVar(value=record.get("status", "Đã xác nhận"))
        status_combo = ttk.Combobox(
            body, textvariable=status_var, values=statuses,
            state="readonly", font=(FONT_FAMILY, 10)
        )
        status_combo.pack(fill="x", ipady=5)

        actions = tk.Frame(body, bg=COLORS["bg"])
        actions.pack(fill="x", pady=(22, 0))

        def save_status():
            selected_status = status_var.get().strip()
            if not selected_status:
                messagebox.showwarning(
                    "Chưa chọn trạng thái", "Vui lòng chọn trạng thái.", parent=win
                )
                return
            try:
                self.service.update_status(self.selected_reservation, selected_status)
                win.destroy()
                self.refresh_all()
                messagebox.showinfo(
                    "Thành công",
                    f"Đã cập nhật trạng thái thành: {selected_status}.",
                    parent=self.root
                )
            except (ValueError, OSError) as exc:
                messagebox.showerror("Lỗi", str(exc), parent=win)

        ttk.Button(
            actions, text="Hủy", style="Ghost.TButton",
            command=win.destroy
        ).pack(side="right", padx=(8, 0))
        ttk.Button(
            actions, text="Lưu trạng thái", style="Success.TButton",
            command=save_status
        ).pack(side="right")

    def add_table_dialog(self):
        if "manage_tables" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được quản lý danh mục bàn."); return
        name = simpledialog.askstring("Thêm bàn", "Tên bàn:", parent=self.root)
        if not name: return
        area = simpledialog.askstring("Thêm bàn", "Khu vực:", initialvalue="Tầng trệt", parent=self.root)
        capacity = simpledialog.askinteger("Thêm bàn", "Sức chứa:", minvalue=1, maxvalue=30, parent=self.root)
        if area and capacity:
            try: self.service.add_table(name, area, capacity); self.table_map.draw(); self.refresh_dashboard()
            except (ValueError, OSError) as exc: messagebox.showerror("Lỗi", str(exc))

    def delete_table_dialog(self):
        if "manage_tables" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được quản lý danh mục bàn."); return
        table_id = simpledialog.askstring("Xóa bàn", "Nhập mã bàn cần xóa (VD: B01):", parent=self.root)
        if table_id and messagebox.askyesno("Xác nhận", f"Xóa bàn {table_id}?"):
            try: self.service.delete_table(table_id.strip().upper()); self.table_map.draw(); self.refresh_dashboard()
            except (ValueError, OSError) as exc: messagebox.showerror("Lỗi", str(exc))

    def import_api(self):
        if not messagebox.askyesno("Nhập API", "Kết nối Random User API để nhập khách hàng mẫu? Cần Internet."): return
        try:
            count = self.service.import_random_customers_api(5); self.refresh_customers()
            messagebox.showinfo("API hoàn tất", f"Đã nhập {count} khách hàng. Dữ liệu thô được lưu tại data/api_customers_last_import.json")
        except (RuntimeError, OSError, ValueError) as exc: messagebox.showerror("Lỗi API", str(exc))

    def export_csv(self):
        try:
            path = self.service.export_csv(); messagebox.showinfo("Xuất báo cáo", f"Đã xuất file:\n{path}")
        except OSError as exc: messagebox.showerror("Lỗi", str(exc))

    def backup(self):
        if "backup" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được sao lưu dữ liệu."); return
        try: path = self.service.backup_all(); messagebox.showinfo("Sao lưu", f"Đã sao lưu dữ liệu tại:\n{path}")
        except OSError as exc: messagebox.showerror("Lỗi", str(exc))

    def restore(self):
        if "backup" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được khôi phục dữ liệu."); return
        if not messagebox.askyesno("Khôi phục", "Khôi phục từng file JSON từ bản sao lưu gần nhất? Dữ liệu hiện tại sẽ được thay thế."): return
        from config import USERS_FILE, TABLES_FILE, CUSTOMERS_FILE, RESERVATIONS_FILE
        stores = [self.auth.store, self.service.table_store, self.service.customer_store, self.service.reservation_store]
        restored = []
        for store in stores:
            try: restored.append(store.restore_latest().name)
            except FileNotFoundError: pass
        messagebox.showinfo("Khôi phục", "Đã khôi phục: " + (", ".join(restored) if restored else "Không tìm thấy bản sao lưu."))
        self.refresh_all()

    def change_password(self):
        win = tk.Toplevel(self.root); win.title("Đổi mật khẩu"); win.geometry("380x330"); win.transient(self.root); win.grab_set()
        win.configure(bg=COLORS["bg"])
        self._dialog_header(win, "Đổi mật khẩu", "Dùng mật khẩu mạnh, tối thiểu 8 ký tự")
        body = tk.Frame(win, bg=COLORS["bg"])
        entries = []
        for label in ("Mật khẩu hiện tại", "Mật khẩu mới", "Nhập lại mật khẩu mới"):
            tk.Label(body, text=label, bg=COLORS["bg"], anchor="w", fg=COLORS["text"], font=(FONT_FAMILY, 9, "bold")).pack(fill="x", pady=(8, 2))
            e = ttk.Entry(body, show="●"); e.pack(fill="x", ipady=3); entries.append(e)
        def save():
            if entries[1].get() != entries[2].get(): messagebox.showerror("Lỗi", "Mật khẩu mới không khớp.", parent=win); return
            try: self.auth.change_password(self.user.username, entries[0].get(), entries[1].get()); messagebox.showinfo("Thành công", "Đã đổi mật khẩu.", parent=win); win.destroy()
            except ValueError as exc: messagebox.showerror("Lỗi", str(exc), parent=win)
        ttk.Button(win, text="CẬP NHẬT", style="Accent.TButton", command=save).pack(side="bottom", pady=14, fill="x", padx=20, ipady=3)
        body.pack(fill="both", expand=True, padx=20, pady=10)

    def logout(self):
        if messagebox.askyesno("Đăng xuất", "Bạn có chắc muốn đăng xuất?"):
            self.user = None; self.root.config(menu=""); self.show_login()


def run_app():
    root = tk.Tk()
    RestaurantApp(root)
    root.mainloop()
