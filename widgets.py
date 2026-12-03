"""Custom Widget: sơ đồ bàn trên Canvas, hỗ trợ kéo thả vị trí bàn."""
import tkinter as tk
from config import COLORS


class TableMapCanvas(tk.Canvas):
    def __init__(self, master, service, on_select=None, **kwargs):
        super().__init__(master, background="#F8FAFC", highlightthickness=0, **kwargs)
        self.service = service
        self.on_select = on_select
        self.positions = {}
        self.selected = None
        self.dragging = None
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Configure>", lambda _e: self.draw())

    def draw(self):
        self.delete("all"); self.positions.clear()
        self.create_text(18, 16, text="SƠ ĐỒ NHÀ HÀNG  •  Kéo bàn để sắp xếp vị trí", anchor="nw",
                         fill=COLORS["muted"], font=("Segoe UI", 10, "bold"))
        reservations = self.service.reservations()
        from datetime import date
        today = date.today().isoformat()
        for table in self.service.tables():
            if not table.get("active", True): continue
            x, y = int(table.get("x", 50)), int(table.get("y", 50))
            booked = any(r["table_id"] == table["table_id"] and r["booking_date"] == today and
                         r["status"] in self.service.ACTIVE_STATUSES for r in reservations)
            color = "#FEE2E2" if booked else "#DCFCE7"
            outline = COLORS["red"] if booked else COLORS["green"]
            self.create_rectangle(x, y, x + 112, y + 72, fill=color, outline=outline, width=2,
                                  tags=("table", table["table_id"]))
            self.create_text(x + 56, y + 24, text=table["name"], fill=COLORS["text"],
                             font=("Segoe UI", 10, "bold"), tags=("table", table["table_id"]))
            self.create_text(x + 56, y + 48, text=f"{table['capacity']} chỗ • {table['area']}",
                             fill=COLORS["muted"], font=("Segoe UI", 8), tags=("table", table["table_id"]))
            self.positions[table["table_id"]] = (x, y)
        self.create_text(20, max(300, self.winfo_height()-20), text="Xanh: chưa có lịch hôm nay     Đỏ: đã có đặt bàn hôm nay",
                         anchor="sw", fill=COLORS["muted"], font=("Segoe UI", 9))

    def _press(self, event):
        found = self.find_withtag("current")
        if not found: return
        tags = self.gettags(found[0])
        table_id = next((t for t in tags if t.startswith("B") and t[1:].isdigit()), None)
        if table_id:
            self.dragging = table_id
            if self.on_select: self.on_select(table_id)

    def _motion(self, event):
        if self.dragging:
            x, y = max(10, event.x - 56), max(35, event.y - 36)
            self.move(self.dragging, x - self.positions[self.dragging][0], y - self.positions[self.dragging][1])
            self.positions[self.dragging] = (x, y)

    def _release(self, _event):
        if self.dragging:
            x, y = self.positions[self.dragging]
            try: self.service.save_table_position(self.dragging, x, y)
            except (ValueError, OSError): pass
            self.dragging = None
            self.draw()

class DateEntry(tk.Frame):
    """Custom DateEntry không cần thư viện ngoài; chọn ngày qua lịch popup."""
    def __init__(self, master, value="", **kwargs):
        import tkinter.ttk as ttk
        from datetime import date
        super().__init__(master, **kwargs)
        self.value = tk.StringVar(value=value or date.today().isoformat())
        self.entry = ttk.Entry(self, textvariable=self.value)
        self.entry.pack(side="left", fill="x", expand=True)
        ttk.Button(self, text="▦", width=3, command=self._open_calendar).pack(side="right", padx=(4, 0))

    def get(self): return self.value.get()
    def set(self, value): self.value.set(value)

    def _open_calendar(self):
        import calendar
        from datetime import date
        popup = tk.Toplevel(self); popup.title("Chọn ngày"); popup.resizable(False, False); popup.transient(self.winfo_toplevel())
        try: current = date.fromisoformat(self.get())
        except ValueError: current = date.today()
        state = {"year": current.year, "month": current.month}
        header = tk.Frame(popup); header.pack(fill="x", padx=8, pady=8)
        body = tk.Frame(popup); body.pack(padx=8, pady=(0, 8))
        def render():
            for child in header.winfo_children(): child.destroy()
            for child in body.winfo_children(): child.destroy()
            tk.Button(header, text="‹", command=lambda: move(-1)).pack(side="left")
            tk.Label(header, text=f"{calendar.month_name[state['month']]} {state['year']}", width=18).pack(side="left")
            tk.Button(header, text="›", command=lambda: move(1)).pack(side="right")
            for col, day_name in enumerate(["T2", "T3", "T4", "T5", "T6", "T7", "CN"]):
                tk.Label(body, text=day_name, width=4, font=("Segoe UI", 8, "bold")).grid(row=0, column=col)
            for row, week in enumerate(calendar.monthcalendar(state["year"], state["month"]), start=1):
                for col, day_num in enumerate(week):
                    if day_num:
                        tk.Button(body, text=str(day_num), width=3, command=lambda d=day_num: choose(d)).grid(row=row, column=col, padx=1, pady=1)
        def move(offset):
            month = state["month"] + offset
            if month < 1: state["year"] -= 1; month = 12
            elif month > 12: state["year"] += 1; month = 1
            state["month"] = month; render()
        def choose(day_num):
            self.value.set(date(state["year"], state["month"], day_num).isoformat()); popup.destroy()
        render()
