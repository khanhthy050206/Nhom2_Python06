"""Giao diện Tkinter cho hệ thống quản lý đặt bàn."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import date
from config import APP_NAME, WINDOW_SIZE, MIN_WINDOW_SIZE, FONT_FAMILY, COLORS
from services import AuthService, RestaurantService
from widgets import TableMapCanvas, DateEntry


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
        self._style()
        self.show_login()

    def _style(self):
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("Treeview", rowheight=29, font=(FONT_FAMILY, 9), background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=(FONT_FAMILY, 9, "bold"), background="#E8EEF8")
        style.configure("TNotebook.Tab", padding=(14, 8), font=(FONT_FAMILY, 9, "bold"))
        style.configure("TButton", padding=6, font=(FONT_FAMILY, 9))

    def _clear(self):
        for child in self.root.winfo_children(): child.destroy()

    def show_login(self):
        self._clear()
        shell = tk.Frame(self.root, bg=COLORS["bg"]); shell.pack(fill="both", expand=True)
        panel = tk.Frame(shell, bg="white", padx=42, pady=35, highlightbackground=COLORS["border"], highlightthickness=1)
        panel.place(relx=.5, rely=.5, anchor="center", width=440)
        tk.Label(panel, text="RESTAURANT", bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 22, "bold")).pack()
        tk.Label(panel, text="HỆ THỐNG QUẢN LÝ ĐẶT BÀN", bg="white", fg=COLORS["muted"], font=(FONT_FAMILY, 10)).pack(pady=(4, 24))
        tk.Label(panel, text="Tên đăng nhập", bg="white", anchor="w").pack(fill="x")
        username = ttk.Entry(panel); username.pack(fill="x", ipady=6, pady=(4, 12)); username.insert(0, "admin")
        tk.Label(panel, text="Mật khẩu", bg="white", anchor="w").pack(fill="x")
        password = ttk.Entry(panel, show="●"); password.pack(fill="x", ipady=6, pady=(4, 18)); password.insert(0, "Admin@123")
        def login():
            try:
                self.user = self.auth.login(username.get(), password.get())
                self.show_main()
            except (ValueError, OSError) as exc: messagebox.showerror("Đăng nhập thất bại", str(exc))
        ttk.Button(panel, text="ĐĂNG NHẬP", command=login).pack(fill="x", ipady=5)
        ttk.Button(panel, text="Tạo tài khoản nhân viên", command=self.register_dialog).pack(fill="x", pady=(9, 0))
        tk.Label(panel, text="Tài khoản mẫu: admin  |  Mật khẩu: Admin@123", bg="white", fg=COLORS["muted"], font=(FONT_FAMILY, 8)).pack(pady=(20, 0))
        password.bind("<Return>", lambda _e: login())

    def register_dialog(self):
        win = tk.Toplevel(self.root); win.title("Tạo tài khoản"); win.geometry("380x330"); win.transient(self.root); win.grab_set()
        fields = {}
        for label, key, secret in [("Tên đăng nhập", "username", False), ("Họ tên", "full_name", False), ("Mật khẩu", "password", True), ("Nhập lại mật khẩu", "confirm", True)]:
            tk.Label(win, text=label).pack(anchor="w", padx=22, pady=(10, 2))
            entry = ttk.Entry(win, show="●" if secret else ""); entry.pack(fill="x", padx=22); fields[key] = entry
        def save():
            if fields["password"].get() != fields["confirm"].get():
                messagebox.showerror("Lỗi", "Mật khẩu nhập lại không khớp.", parent=win); return
            try:
                self.auth.register(fields["username"].get(), fields["full_name"].get(), fields["password"].get(), "staff")
                messagebox.showinfo("Thành công", "Đã tạo tài khoản nhân viên.", parent=win); win.destroy()
            except (ValueError, OSError) as exc: messagebox.showerror("Không thể tạo tài khoản", str(exc), parent=win)
        ttk.Button(win, text="TẠO TÀI KHOẢN", command=save).pack(pady=18)

    def show_main(self):
        self._clear()
        top = tk.Frame(self.root, bg=COLORS["navy"], height=66); top.pack(fill="x"); top.pack_propagate(False)
        tk.Label(top, text="RESTAURANT  /  QUẢN LÝ ĐẶT BÀN", bg=COLORS["navy"], fg="white", font=(FONT_FAMILY, 15, "bold")).pack(side="left", padx=22, pady=18)
        tk.Label(top, text=f"{self.user.full_name}  •  {'Quản trị viên' if self.user.role == 'admin' else 'Nhân viên'}", bg=COLORS["navy"], fg="#DBEAFE").pack(side="right", padx=18)
        self._build_menu()
        self.notebook = ttk.Notebook(self.root); self.notebook.pack(fill="both", expand=True, padx=14, pady=12)
        self._build_dashboard(); self._build_reservations(); self._build_tables(); self._build_customers(); self._build_statistics()
        self.refresh_all()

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

    def _section(self, parent, title, subtitle=""):
        frame = tk.Frame(parent, bg=COLORS["bg"]); frame.pack(fill="x", pady=(0, 12))
        tk.Label(frame, text=title, bg=COLORS["bg"], fg=COLORS["navy"], font=(FONT_FAMILY, 17, "bold")).pack(anchor="w")
        if subtitle: tk.Label(frame, text=subtitle, bg=COLORS["bg"], fg=COLORS["muted"]).pack(anchor="w", pady=(3, 0))

    def _build_dashboard(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=16); self.notebook.add(tab, text="Tổng quan")
        self._section(tab, "Tổng quan nhà hàng", "Theo dõi nhanh tình hình đặt bàn và hoạt động hôm nay")
        cards = tk.Frame(tab, bg=COLORS["bg"]); cards.pack(fill="x", pady=10)
        self.dashboard_values = {}
        for key, title in [("total", "Đặt bàn hôm nay"), ("active", "Phiếu hiệu lực"), ("deposits", "Tổng tiền cọc"), ("utilization", "Tỷ lệ sử dụng bàn")]:
            card = tk.Frame(cards, bg="white", padx=18, pady=15, highlightbackground=COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(card, text=title, bg="white", fg=COLORS["muted"]).pack(anchor="w")
            value = tk.Label(card, text="—", bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 21, "bold")); value.pack(anchor="w", pady=(8, 0)); self.dashboard_values[key] = value
        lower = tk.Frame(tab, bg=COLORS["bg"]); lower.pack(fill="both", expand=True, pady=12)
        left = tk.Frame(lower, bg="white", padx=14, pady=12); left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(left, text="Lịch đặt bàn hôm nay", bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 11, "bold")).pack(anchor="w")
        self.today_tree = self._tree(left, [("code", "Mã đặt", 100), ("customer", "Khách hàng", 150), ("table", "Bàn", 70), ("time", "Giờ", 100), ("status", "Trạng thái", 120)])
        right = tk.Frame(lower, bg="white", padx=14, pady=12); right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        tk.Label(right, text="Trạng thái bàn", bg="white", fg=COLORS["navy"], font=(FONT_FAMILY, 11, "bold")).pack(anchor="w")
        self.mini_canvas = tk.Canvas(right, bg="white", height=250, highlightthickness=0); self.mini_canvas.pack(fill="both", expand=True)

    def _tree(self, parent, columns):
        wrap = tk.Frame(parent, bg="white"); wrap.pack(fill="both", expand=True, pady=(8, 0))
        names = [c[0] for c in columns]
        tree = ttk.Treeview(wrap, columns=names, show="headings", selectmode="browse")
        for key, title, width in columns: tree.heading(key, text=title); tree.column(key, width=width, minwidth=60, anchor="w")
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview); tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        return tree

    def _build_reservations(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=16); self.notebook.add(tab, text="Đặt bàn")
        self._section(tab, "Quản lý đặt bàn", "Thêm mới, cập nhật, hủy và tìm kiếm phiếu đặt chỗ")
        bar = tk.Frame(tab, bg=COLORS["bg"]); bar.pack(fill="x", pady=(0, 8))
        self.search_var = tk.StringVar(); ttk.Entry(bar, textvariable=self.search_var, width=28).pack(side="left", padx=(0, 7))
        ttk.Button(bar, text="Tìm theo mã / tên / SĐT", command=self.refresh_reservations).pack(side="left")
        self.filter_date = tk.StringVar(); ttk.Entry(bar, textvariable=self.filter_date, width=13).pack(side="left", padx=(14, 5)); self.filter_date.set("")
        ttk.Button(bar, text="Lọc ngày (YYYY-MM-DD)", command=self.refresh_reservations).pack(side="left")
        self.filter_status = tk.StringVar(value="Tất cả")
        ttk.Combobox(bar, textvariable=self.filter_status, values=["Tất cả", "Đã xác nhận", "Đã đến", "Đang phục vụ", "Hoàn thành", "Đã hủy", "Vắng mặt"], state="readonly", width=16).pack(side="left", padx=10)
        ttk.Button(bar, text="Lọc trạng thái", command=self.refresh_reservations).pack(side="left")
        self.res_tree = self._tree(tab, [("id", "Mã đặt", 90), ("name", "Khách hàng", 145), ("phone", "Điện thoại", 105), ("table", "Bàn", 65), ("date", "Ngày", 95), ("time", "Thời gian", 105), ("guests", "Khách", 55), ("deposit", "Tiền cọc", 90), ("status", "Trạng thái", 110)])
        self.res_tree.bind("<<TreeviewSelect>>", self._select_reservation)
        buttons = tk.Frame(tab, bg=COLORS["bg"]); buttons.pack(fill="x", pady=10)
        ttk.Button(buttons, text="＋ Đặt bàn mới", command=self.reservation_dialog).pack(side="left", padx=(0, 7))
        ttk.Button(buttons, text="✎ Cập nhật", command=self.edit_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="Chuyển bàn", command=self.transfer_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="Hủy đặt bàn", command=self.cancel_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="Cập nhật trạng thái", command=self.status_selected).pack(side="left", padx=7)
        ttk.Button(buttons, text="Làm mới", command=self.refresh_reservations).pack(side="right")

    def _build_tables(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=16); self.notebook.add(tab, text="Sơ đồ bàn")
        self._section(tab, "Sơ đồ bàn nhà hàng", "Kéo thả bàn để thay đổi vị trí. Màu đỏ biểu thị bàn đã có lịch hôm nay.")
        self.table_map = TableMapCanvas(tab, self.service, on_select=lambda _id: None, height=470)
        self.table_map.pack(fill="both", expand=True)
        actions = tk.Frame(tab, bg=COLORS["bg"]); actions.pack(fill="x", pady=10)
        table_add = ttk.Button(actions, text="Thêm bàn", command=self.add_table_dialog)
        table_add.pack(side="left")
        table_delete = ttk.Button(actions, text="Xóa bàn đang chọn", command=self.delete_table_dialog)
        table_delete.pack(side="left", padx=8)
        if "manage_tables" not in self.user.permissions():
            table_add.state(["disabled"]); table_delete.state(["disabled"])
        ttk.Button(actions, text="Vẽ lại sơ đồ", command=self.table_map.draw).pack(side="right")

    def _build_customers(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=16); self.notebook.add(tab, text="Khách hàng")
        self._section(tab, "Danh sách khách hàng", "Thông tin khách được tự động cập nhật khi tạo phiếu đặt bàn")
        self.customer_tree = self._tree(tab, [("id", "Mã khách", 100), ("name", "Họ tên", 200), ("phone", "Điện thoại", 140), ("email", "Email", 230), ("note", "Ghi chú", 250)])
        bar = tk.Frame(tab, bg=COLORS["bg"]); bar.pack(fill="x", pady=10)
        ttk.Button(bar, text="Nhập khách hàng mẫu từ API", command=self.import_api).pack(side="left")
        ttk.Button(bar, text="Làm mới", command=self.refresh_customers).pack(side="left", padx=8)

    def _build_statistics(self):
        tab = tk.Frame(self.notebook, bg=COLORS["bg"], padx=18, pady=16); self.notebook.add(tab, text="Thống kê")
        self._section(tab, "Thống kê và báo cáo", "Tổng hợp tình hình đặt bàn và tỷ lệ sử dụng bàn")
        bar = tk.Frame(tab, bg=COLORS["bg"]); bar.pack(fill="x")
        ttk.Button(bar, text="Thống kê hôm nay", command=self.refresh_statistics).pack(side="left")
        ttk.Button(bar, text="Thống kê toàn bộ", command=lambda: self.refresh_statistics(all_time=True)).pack(side="left", padx=8)
        ttk.Button(bar, text="Xuất CSV", command=self.export_csv).pack(side="right")
        self.stats_text = tk.Label(tab, text="", bg=COLORS["bg"], fg=COLORS["text"], font=(FONT_FAMILY, 11), justify="left"); self.stats_text.pack(anchor="w", pady=14)
        self.chart = tk.Canvas(tab, bg="white", height=310, highlightbackground=COLORS["border"], highlightthickness=1); self.chart.pack(fill="both", expand=True)

    def refresh_all(self):
        self.refresh_dashboard(); self.refresh_reservations(); self.refresh_customers(); self.refresh_statistics(); self.table_map.draw()

    def refresh_dashboard(self):
        stats = self.service.statistics(date.today().isoformat())
        self.dashboard_values["total"].config(text=str(stats["total"]))
        self.dashboard_values["active"].config(text=str(stats["active"]))
        self.dashboard_values["deposits"].config(text=f"{stats['deposits']:,.0f} đ")
        self.dashboard_values["utilization"].config(text=f"{stats['utilization']}%")
        for item in self.today_tree.get_children(): self.today_tree.delete(item)
        for r in self.service.search_reservations(date=date.today().isoformat()):
            self.today_tree.insert("", "end", values=(r["reservation_id"], r["customer_name"], r["table_id"], f"{r['start_time']}–{r['end_time']}", r["status"]))
        self.mini_canvas.delete("all")
        tables = self.service.tables(); active = self.service.reservations()
        for i, table in enumerate(tables):
            if not table.get("active", True): continue
            booked = any(r["table_id"] == table["table_id"] and r["booking_date"] == date.today().isoformat() and r["status"] in self.service.ACTIVE_STATUSES for r in active)
            x, y = 18 + (i % 4) * 105, 20 + (i // 4) * 65
            self.mini_canvas.create_rectangle(x, y, x+82, y+42, fill="#FEE2E2" if booked else "#DCFCE7", outline="#DC2626" if booked else "#16A34A")
            self.mini_canvas.create_text(x+41, y+21, text=table["table_id"], font=(FONT_FAMILY, 9, "bold"))

    def refresh_reservations(self):
        for item in self.res_tree.get_children(): self.res_tree.delete(item)
        rows = self.service.search_reservations(self.search_var.get(), self.filter_date.get().strip(), self.filter_status.get())
        for r in rows:
            self.res_tree.insert("", "end", iid=r["reservation_id"], values=(r["reservation_id"], r["customer_name"], r["phone"], r["table_id"], r["booking_date"], f"{r['start_time']}–{r['end_time']}", r["guests"], f"{r['deposit']:,.0f}", r["status"]))

    def refresh_customers(self):
        for item in self.customer_tree.get_children(): self.customer_tree.delete(item)
        for c in self.service.customers(): self.customer_tree.insert("", "end", values=(c["customer_id"], c["full_name"], c["phone"], c.get("email", ""), c.get("note", "")))

    def refresh_statistics(self, all_time=False):
        stats = self.service.statistics(None if all_time else date.today().isoformat())
        self.stats_text.config(text=f"Tổng phiếu: {stats['total']}     Phiếu hiệu lực: {stats['active']}     Đã hủy: {stats['cancelled']}\nTổng tiền cọc (không tính phiếu hủy): {stats['deposits']:,.0f} VNĐ     Tỷ lệ bàn có lịch: {stats['utilization']}%")
        self.chart.delete("all")
        counts = stats["by_status"] or {"Chưa có dữ liệu": 0}
        width = max(600, self.chart.winfo_width()); max_value = max(counts.values()) or 1
        self.chart.create_text(20, 18, text="SỐ LƯỢNG PHIẾU THEO TRẠNG THÁI", anchor="nw", font=(FONT_FAMILY, 10, "bold"), fill=COLORS["navy"])
        for i, (label, value) in enumerate(counts.items()):
            y = 62 + i * 43; self.chart.create_text(20, y+10, text=label, anchor="w", fill=COLORS["text"])
            self.chart.create_rectangle(160, y, 160 + (width-230)*value/max_value, y+22, fill=COLORS["blue"], outline="")
            self.chart.create_text(170 + (width-230)*value/max_value, y+11, text=str(value), anchor="w", fill=COLORS["text"])

    def _select_reservation(self, _event=None):
        selection = self.res_tree.selection(); self.selected_reservation = selection[0] if selection else None

    def reservation_dialog(self, record=None):
        win = tk.Toplevel(self.root); win.title("Cập nhật đặt bàn" if record else "Tạo phiếu đặt bàn"); win.geometry("560x780"); win.minsize(520, 740); win.transient(self.root); win.grab_set()
        fields = {}
        values = record or {}
        table_ids = [t["table_id"] for t in self.service.tables() if t.get("active", True)]
        form = tk.Frame(win, padx=22, pady=15); form.pack(fill="both", expand=True)
        definitions = [("Họ tên khách hàng", "customer_name", ""), ("Số điện thoại", "phone", ""), ("Email", "email", ""),
                       ("Bàn", "table_id", table_ids[0] if table_ids else ""), ("Ngày (YYYY-MM-DD)", "booking_date", date.today().isoformat()),
                       ("Giờ bắt đầu (HH:MM)", "start_time", "18:00"), ("Giờ kết thúc (HH:MM)", "end_time", "20:00"),
                       ("Số khách", "guests", "2"), ("Tiền cọc (VNĐ)", "deposit", "0"), ("Ghi chú", "note", "")]
        for label, key, default in definitions:
            tk.Label(form, text=label, anchor="w").pack(fill="x", pady=(6, 1))
            initial = values.get(key, default)
            if key == "table_id":
                widget = ttk.Combobox(form, values=table_ids, state="readonly"); widget.set(initial)
            elif key == "booking_date":
                widget = DateEntry(form, value=str(initial))
            else:
                widget = ttk.Entry(form); widget.insert(0, str(initial))
            widget.pack(fill="x", ipady=2 if key == "booking_date" else 4); fields[key] = widget
        def save():
            data = {key: widget.get().strip() for key, widget in fields.items()}
            try:
                if record:
                    self.service.update_reservation(record["reservation_id"], **data)
                else: self.service.create_reservation(**data)
                win.destroy(); self.refresh_all(); messagebox.showinfo("Thành công", "Đã lưu thông tin đặt bàn.")
            except (ValueError, OSError, TypeError) as exc: messagebox.showerror("Không thể lưu", str(exc), parent=win)
        ttk.Button(win, text="HOÀN TẤT", command=save).pack(side="bottom", fill="x", padx=22, pady=14, ipady=7)

    def edit_selected(self):
        if not self.selected_reservation: messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần cập nhật."); return
        record = next((r for r in self.service.reservations() if r["reservation_id"] == self.selected_reservation), None)
        if record: self.reservation_dialog(record)

    def transfer_selected(self):
        if not self.selected_reservation:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần chuyển bàn."); return
        record = next((r for r in self.service.reservations() if r["reservation_id"] == self.selected_reservation), None)
        if not record: return
        options = [t["table_id"] for t in self.service.tables() if t.get("active", True) and t["table_id"] != record["table_id"]]
        if not options:
            messagebox.showwarning("Không có bàn", "Nhà hàng chưa có bàn khác để chuyển."); return
        target = simpledialog.askstring("Chuyển bàn", "Nhập mã bàn mới:\n" + ", ".join(options), parent=self.root)
        if target:
            try:
                self.service.update_reservation(record["reservation_id"], table_id=target.strip().upper())
                self.refresh_all(); messagebox.showinfo("Thành công", f"Đã chuyển {record['reservation_id']} sang bàn {target.strip().upper()}.")
            except (ValueError, OSError) as exc: messagebox.showerror("Không thể chuyển bàn", str(exc))

    def cancel_selected(self):
        if "delete_reservation" not in self.user.permissions():
            messagebox.showwarning("Không đủ quyền", "Chỉ quản trị viên được hủy phiếu đặt bàn."); return
        if not self.selected_reservation: messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu cần hủy."); return
        if messagebox.askyesno("Xác nhận hủy", f"Bạn có chắc muốn hủy {self.selected_reservation}?"):
            try: self.service.cancel_reservation(self.selected_reservation); self.refresh_all()
            except (ValueError, OSError) as exc: messagebox.showerror("Lỗi", str(exc))

    def status_selected(self):
        if not self.selected_reservation: messagebox.showwarning("Chưa chọn", "Vui lòng chọn phiếu."); return
        status = simpledialog.askstring("Cập nhật trạng thái", "Nhập: Đã đến / Đang phục vụ / Hoàn thành / Vắng mặt", parent=self.root)
        if status:
            try: self.service.update_status(self.selected_reservation, status.strip()); self.refresh_all()
            except (ValueError, OSError) as exc: messagebox.showerror("Lỗi", str(exc))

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
        win = tk.Toplevel(self.root); win.title("Đổi mật khẩu"); win.geometry("360x250"); win.transient(self.root); win.grab_set()
        entries = []
        for label in ("Mật khẩu hiện tại", "Mật khẩu mới", "Nhập lại mật khẩu mới"):
            tk.Label(win, text=label).pack(anchor="w", padx=20, pady=(10, 2)); e = ttk.Entry(win, show="●"); e.pack(fill="x", padx=20); entries.append(e)
        def save():
            if entries[1].get() != entries[2].get(): messagebox.showerror("Lỗi", "Mật khẩu mới không khớp.", parent=win); return
            try: self.auth.change_password(self.user.username, entries[0].get(), entries[1].get()); messagebox.showinfo("Thành công", "Đã đổi mật khẩu.", parent=win); win.destroy()
            except ValueError as exc: messagebox.showerror("Lỗi", str(exc), parent=win)
        ttk.Button(win, text="CẬP NHẬT", command=save).pack(pady=15)

    def logout(self):
        if messagebox.askyesno("Đăng xuất", "Bạn có chắc muốn đăng xuất?"):
            self.user = None; self.show_login()


def run_app():
    root = tk.Tk()
    RestaurantApp(root)
    root.mainloop()
