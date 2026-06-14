import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json, os, calendar, csv
from datetime import datetime
from collections import defaultdict

# ─────────────────────────────────────────
#  THEME
# ─────────────────────────────────────────
BG      = "#0D0F14"
SURFACE = "#161A22"
CARD    = "#1E2330"
BORDER  = "#2A3045"
ACCENT  = "#6C63FF"
ACCENT2 = "#FF6584"
GREEN   = "#43E97B"
YELLOW  = "#F7971E"
TEAL    = "#38BDF8"
TEXT    = "#E8EAF0"
SUBTEXT = "#8A90A2"
WHITE   = "#FFFFFF"

CATS = ["🍔 Food","🚗 Transport","🏠 Housing","💊 Health",
        "🎮 Entertainment","👕 Shopping","📚 Education","✈️ Travel","💼 Others"]

CAT_COLORS = [ACCENT, ACCENT2, GREEN, YELLOW, TEAL,
              "#F472B6", "#A78BFA", "#34D399", "#FB923C"]

DATA_FILE = os.path.join(os.path.expanduser("~"), "expenses_data.json")

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ─────────────────────────────────────────
#  CALENDAR POPUP
# ─────────────────────────────────────────
class CalendarPopup(tk.Toplevel):
    def __init__(self, parent, date_var):
        super().__init__(parent)
        self.date_var = date_var
        self.overrideredirect(True)
        self.configure(bg=BORDER)
        self.resizable(False, False)

        try:
            d = datetime.strptime(date_var.get(), "%Y-%m-%d")
            self._year, self._month = d.year, d.month
        except Exception:
            now = datetime.today()
            self._year, self._month = now.year, now.month

        self._build()
        self._position(parent)
        self.grab_set()
        self.bind("<Escape>", lambda _: self.destroy())

    def _position(self, parent):
        parent.update_idletasks()
        x = parent.winfo_rootx()
        y = parent.winfo_rooty() + parent.winfo_height()
        sw = parent.winfo_screenwidth()
        self.update_idletasks()
        pw = self.winfo_reqwidth()
        if x + pw > sw:
            x = sw - pw - 10
        self.geometry(f"+{x}+{y}")

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        outer = tk.Frame(self, bg=CARD, padx=2, pady=2)
        outer.pack(fill="both", expand=True)

        # Header
        hdr = tk.Frame(outer, bg=SURFACE, padx=8, pady=8)
        hdr.pack(fill="x")
        tk.Button(hdr, text="◀", bg=SURFACE, fg=ACCENT, relief="flat",
                  font=("Segoe UI", 11, "bold"), cursor="hand2",
                  command=self._prev_month).pack(side="left")
        tk.Button(hdr, text="▶", bg=SURFACE, fg=ACCENT, relief="flat",
                  font=("Segoe UI", 11, "bold"), cursor="hand2",
                  command=self._next_month).pack(side="right")
        month_name = datetime(self._year, self._month, 1).strftime("%B %Y")
        tk.Label(hdr, text=month_name, bg=SURFACE, fg=WHITE,
                 font=("Courier New", 12, "bold")).pack(side="left", expand=True)

        # Day headers
        days_frame = tk.Frame(outer, bg=CARD, pady=6)
        days_frame.pack(fill="x", padx=8)
        for i, d in enumerate(["Mo","Tu","We","Th","Fr","Sa","Su"]):
            tk.Label(days_frame, text=d, bg=CARD,
                     fg=ACCENT if d in ("Sa","Su") else SUBTEXT,
                     font=("Segoe UI", 8, "bold"), width=3).grid(row=0, column=i, padx=2)

        # Days grid
        grid = tk.Frame(outer, bg=CARD, padx=8, pady=4)
        grid.pack(fill="both", expand=True)

        today = datetime.today()
        cal = calendar.monthcalendar(self._year, self._month)
        try:
            sel = datetime.strptime(self.date_var.get(), "%Y-%m-%d")
        except Exception:
            sel = None

        for r, week in enumerate(cal):
            for c, day in enumerate(week):
                if day == 0:
                    tk.Label(grid, text="", bg=CARD, width=3).grid(row=r, column=c, padx=2, pady=2)
                    continue
                is_today = (day == today.day and self._month == today.month and self._year == today.year)
                is_sel   = sel and (day == sel.day and self._month == sel.month and self._year == sel.year)
                weekend  = c >= 5

                if is_sel:
                    bg_c, fg_c = ACCENT, WHITE
                elif is_today:
                    bg_c, fg_c = "#2A2060", ACCENT
                else:
                    bg_c, fg_c = CARD, (ACCENT2 if weekend else TEXT)

                btn = tk.Button(grid, text=str(day), bg=bg_c, fg=fg_c,
                                relief="flat", cursor="hand2", width=3,
                                font=("Segoe UI", 9, "bold" if (is_today or is_sel) else "normal"),
                                activebackground=ACCENT, activeforeground=WHITE,
                                command=lambda d=day: self._pick(d))
                btn.grid(row=r, column=c, padx=2, pady=2, ipady=4)
                if not is_sel:
                    _hover(btn, bg_c, BORDER)

        # Today shortcut
        today_btn = tk.Button(outer, text="Today", bg=SURFACE, fg=ACCENT,
                              relief="flat", cursor="hand2", pady=6,
                              font=("Segoe UI", 9),
                              command=lambda: self._pick_date(today.year, today.month, today.day))
        today_btn.pack(fill="x", padx=8, pady=(4, 8))

    def _prev_month(self):
        self._month -= 1
        if self._month < 1:
            self._month = 12; self._year -= 1
        self._build()

    def _next_month(self):
        self._month += 1
        if self._month > 12:
            self._month = 1; self._year += 1
        self._build()

    def _pick(self, day):
        self._pick_date(self._year, self._month, day)

    def _pick_date(self, y, m, d):
        self.date_var.set(f"{y:04d}-{m:02d}-{d:02d}")
        self.destroy()


# ─────────────────────────────────────────
#  CHART VIEW
# ─────────────────────────────────────────
class ChartView(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        tk.Label(self, text="ANALYTICS", font=("Courier New", 13, "bold"),
                 bg=BG, fg=ACCENT, pady=16).grid(row=0, column=0, columnspan=2,
                                                   sticky="w", padx=28)

        # Bar chart card
        bar_card = tk.Frame(self, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        bar_card.grid(row=1, column=0, sticky="nsew", padx=(28, 8), pady=(0, 20))
        bar_card.rowconfigure(1, weight=1)
        bar_card.columnconfigure(0, weight=1)
        tk.Label(bar_card, text="Monthly Spending", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=TEXT, pady=12).grid(row=0, column=0, sticky="w", padx=16)
        self.bar_canvas = tk.Canvas(bar_card, bg=CARD, bd=0, highlightthickness=0, height=260)
        self.bar_canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Donut chart card
        donut_card = tk.Frame(self, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        donut_card.grid(row=1, column=1, sticky="nsew", padx=(8, 28), pady=(0, 20))
        donut_card.rowconfigure(1, weight=1)
        donut_card.columnconfigure(0, weight=1)
        tk.Label(donut_card, text="Spending by Category", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=TEXT, pady=12).grid(row=0, column=0, sticky="w", padx=16)
        self.donut_canvas = tk.Canvas(donut_card, bg=CARD, bd=0, highlightthickness=0, height=220)
        self.donut_canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 6))
        self.legend_frame = tk.Frame(donut_card, bg=CARD)
        self.legend_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))

    def draw(self, expenses):
        self._draw_bar(expenses)
        self._draw_donut(expenses)

    def _draw_bar(self, expenses):
        c = self.bar_canvas
        c.delete("all")
        c.update_idletasks()
        W = c.winfo_width() or 400
        H = c.winfo_height() or 240

        months_data = {}
        for e in expenses:
            try:
                m = e["date"][:7]
                months_data[m] = months_data.get(m, 0) + e["amount"]
            except Exception:
                pass

        sorted_months = sorted(months_data.keys())[-6:]
        if not sorted_months:
            c.create_text(W // 2, H // 2, text="No data yet — add some expenses!",
                          fill=SUBTEXT, font=("Segoe UI", 11))
            return

        values = [months_data[m] for m in sorted_months]
        max_val = max(values) or 1
        pad_l, pad_r, pad_t, pad_b = 60, 20, 20, 48
        chart_w = W - pad_l - pad_r
        chart_h = H - pad_t - pad_b
        n = len(sorted_months)
        bar_w = max(12, int(chart_w / n * 0.52))
        gap = chart_w / n

        # Grid lines
        for i in range(5):
            y = pad_t + chart_h - (chart_h * i / 4)
            c.create_line(pad_l, y, W - pad_r, y, fill=BORDER, dash=(4, 4))
            val = max_val * i / 4
            label = f"₹{val/1000:.0f}k" if val >= 1000 else f"₹{val:.0f}"
            c.create_text(pad_l - 6, y, text=label, anchor="e",
                          fill=SUBTEXT, font=("Segoe UI", 7))

        # Bars
        for i, (month, val) in enumerate(zip(sorted_months, values)):
            x_center = pad_l + gap * (i + 0.5)
            bar_h = max(4, int(chart_h * val / max_val))
            x0 = x_center - bar_w / 2
            x1 = x_center + bar_w / 2
            y0 = pad_t + chart_h - bar_h
            y1 = pad_t + chart_h

            c.create_rectangle(x0 + 3, y0 + 4, x1 + 3, y1 + 2, fill="#0A0C10", outline="")
            c.create_rectangle(x0, y0, x1, y1, fill=ACCENT, outline="")
            c.create_rectangle(x0, y0, x0 + bar_w * 0.35, y1, fill="#8B83FF", outline="")
            # Top cap
            c.create_rectangle(x0, y0, x1, y0 + 4, fill="#A09AFF", outline="")

            label_v = f"₹{val/1000:.1f}k" if val >= 1000 else f"₹{val:.0f}"
            c.create_text(x_center, y0 - 7, text=label_v,
                          fill=TEXT, font=("Segoe UI", 7, "bold"), anchor="s")
            label_m = datetime.strptime(month, "%Y-%m").strftime("%b '%y")
            c.create_text(x_center, y1 + 14, text=label_m,
                          fill=SUBTEXT, font=("Segoe UI", 8), anchor="n")

        c.create_line(pad_l, pad_t + chart_h, W - pad_r, pad_t + chart_h,
                      fill=BORDER, width=1)

    def _draw_donut(self, expenses):
        c = self.donut_canvas
        c.delete("all")
        for w in self.legend_frame.winfo_children():
            w.destroy()
        c.update_idletasks()
        W = c.winfo_width() or 320
        H = c.winfo_height() or 200

        cat_totals = defaultdict(float)
        for e in expenses:
            cat_totals[e["category"]] += e["amount"]

        if not cat_totals:
            c.create_text(W // 2, H // 2, text="No data yet",
                          fill=SUBTEXT, font=("Segoe UI", 11))
            return

        total = sum(cat_totals.values())
        items = sorted(cat_totals.items(), key=lambda x: -x[1])

        cx, cy = W // 2, H // 2
        r_outer = min(W, H) // 2 - 14
        r_inner = int(r_outer * 0.52)

        start = -90.0
        for idx, (cat, val) in enumerate(items):
            extent = 360.0 * val / total
            color  = CAT_COLORS[idx % len(CAT_COLORS)]
            c.create_arc(cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer,
                         start=start, extent=extent,
                         fill=color, outline=CARD, width=2, style="pieslice")
            start += extent

        c.create_oval(cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner,
                      fill=CARD, outline="")
        c.create_text(cx, cy - 10, text="Total", fill=SUBTEXT, font=("Segoe UI", 9))
        c.create_text(cx, cy + 10, text=f"₹{total:,.0f}", fill=WHITE,
                      font=("Courier New", 11, "bold"))

        # Legend (max 6)
        for col_idx, (cat, val) in enumerate(items[:6]):
            color = CAT_COLORS[col_idx % len(CAT_COLORS)]
            pct = val / total * 100
            row_f = tk.Frame(self.legend_frame, bg=CARD)
            row_f.grid(row=col_idx // 2, column=col_idx % 2, sticky="ew", padx=4, pady=1)
            self.legend_frame.columnconfigure(col_idx % 2, weight=1)
            tk.Frame(row_f, bg=color, width=9, height=9).pack(side="left", padx=(0, 5))
            short = cat.split(" ", 1)[-1] if " " in cat else cat
            tk.Label(row_f, text=f"{short}  {pct:.0f}%",
                     bg=CARD, fg=TEXT, font=("Segoe UI", 8)).pack(side="left")


# ─────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────
class ExpenseTracker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Spendr — Expense Tracker")
        self.geometry("1120x740")
        self.minsize(980, 660)
        self.configure(bg=BG)
        self.resizable(True, True)

        self.expenses = load_data()
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._sidebar()
        self._main_panel()

    # ── SIDEBAR ──────────────────────────
    def _sidebar(self):
        sb = tk.Frame(self, bg=SURFACE, width=268)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.columnconfigure(0, weight=1)

        logo = tk.Frame(sb, bg=SURFACE, pady=26)
        logo.grid(row=0, column=0, sticky="ew")
        tk.Label(logo, text="💸", font=("Segoe UI Emoji", 30),
                 bg=SURFACE, fg=ACCENT).pack()
        tk.Label(logo, text="S P E N D R", font=("Courier New", 15, "bold"),
                 bg=SURFACE, fg=WHITE).pack()
        tk.Label(logo, text="personal finance", font=("Segoe UI", 9),
                 bg=SURFACE, fg=SUBTEXT).pack()

        divider(sb, row=1)

        form = tk.Frame(sb, bg=SURFACE, padx=20)
        form.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        form.columnconfigure(0, weight=1)

        section_label(form, "NEW EXPENSE", 0)

        self.desc_var = tk.StringVar()
        self.amt_var  = tk.StringVar()
        self.cat_var  = tk.StringVar(value=CATS[0])
        self.date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))

        field_label(form, "Description", 1)
        styled_entry(form, self.desc_var, 2)

        field_label(form, "Amount (₹)", 3)
        styled_entry(form, self.amt_var, 4)

        field_label(form, "Category", 5)
        self._cat_menu(form, 6)

        field_label(form, "Date  (click 📅 to pick)", 7)
        self._date_field(form, 8)

        add_btn = tk.Button(form, text="＋  Add Expense",
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT, fg=WHITE, activebackground="#5A52D5",
            relief="flat", cursor="hand2", pady=10,
            command=self._add_expense)
        add_btn.grid(row=9, column=0, sticky="ew", pady=(16, 0))
        _hover(add_btn, ACCENT, "#5A52D5")

        clear_btn = tk.Button(form, text="Clear",
            font=("Segoe UI", 9), bg=CARD, fg=SUBTEXT,
            activebackground=BORDER, relief="flat", cursor="hand2", pady=6,
            command=self._clear_form)
        clear_btn.grid(row=10, column=0, sticky="ew", pady=(6, 0))

    def _date_field(self, parent, row):
        frame = tk.Frame(parent, bg=CARD,
                         highlightthickness=1, highlightbackground=BORDER)
        frame.grid(row=row, column=0, sticky="ew", pady=(2, 8))
        frame.columnconfigure(0, weight=1)

        self._date_entry = tk.Entry(frame, textvariable=self.date_var,
                         bg=CARD, fg=TEXT, insertbackground=TEXT,
                         relief="flat", font=("Segoe UI", 11), bd=0)
        self._date_entry.grid(row=0, column=0, sticky="ew", padx=(8, 0), ipady=8)

        cal_btn = tk.Label(frame, text="📅", bg=CARD, fg=ACCENT,
                           font=("Segoe UI Emoji", 13), cursor="hand2", padx=8)
        cal_btn.grid(row=0, column=1)
        cal_btn.bind("<Button-1>", lambda e: self._open_calendar(cal_btn))
        self._date_entry.bind("<Button-1>", lambda e: self._open_calendar(self._date_entry))

    def _open_calendar(self, widget):
        CalendarPopup(widget, self.date_var)

    # ── MAIN PANEL ───────────────────────
    def _main_panel(self):
        main = tk.Frame(self, bg=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=(1, 0))
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        # Header
        hdr = tk.Frame(main, bg=BG, pady=22, padx=28)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)
        tk.Label(hdr, text="Dashboard", font=("Courier New", 22, "bold"),
                 bg=BG, fg=WHITE).grid(row=0, column=0, sticky="w")
        tk.Label(hdr, text=datetime.today().strftime("%A, %d %B %Y"),
                 font=("Segoe UI", 10), bg=BG, fg=SUBTEXT).grid(row=1, column=0, sticky="w")

        sf = tk.Frame(hdr, bg=CARD, padx=10, pady=6)
        sf.grid(row=0, column=2, rowspan=2, sticky="e")
        tk.Label(sf, text="🔍", bg=CARD, fg=SUBTEXT,
                 font=("Segoe UI Emoji", 11)).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._refresh())
        se = tk.Entry(sf, textvariable=self.search_var, bg=CARD, fg=TEXT,
                      insertbackground=TEXT, relief="flat",
                      font=("Segoe UI", 11), width=18, bd=0)
        se.pack(side="left", padx=(4, 0))
        se.insert(0, "Search expenses…")
        se.bind("<FocusIn>",  lambda e: se.delete(0, "end") if se.get() == "Search expenses…" else None)
        se.bind("<FocusOut>", lambda e: se.insert(0, "Search expenses…") if se.get() == "" else None)

        # Stat cards
        stats = tk.Frame(main, bg=BG, padx=28)
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 4))
        for c in range(4):
            stats.columnconfigure(c, weight=1)
        self.card_total   = StatCard(stats, "Total Spent",  "₹0", ACCENT,  0)
        self.card_month   = StatCard(stats, "This Month",   "₹0", GREEN,   1)
        self.card_today   = StatCard(stats, "Today",        "₹0", YELLOW,  2)
        self.card_entries = StatCard(stats, "Transactions", "0",  ACCENT2, 3)

        # Tabs
        tab_bar = tk.Frame(main, bg=BG, padx=28, pady=4)
        tab_bar.grid(row=2, column=0, sticky="ew")
        self.active_tab = tk.StringVar(value="list")
        for label, val in [("📋  Expenses", "list"), ("📊  Analytics", "chart")]:
            btn = tk.Button(tab_bar, text=label,
                            font=("Segoe UI", 10, "bold"),
                            relief="flat", cursor="hand2",
                            padx=18, pady=8,
                            command=lambda v=val: self._switch_tab(v))
            btn.pack(side="left", padx=(0, 4))
            setattr(self, f"tab_btn_{val}", btn)
        self._style_tabs()

        # Content
        content = tk.Frame(main, bg=BG)
        content.grid(row=3, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        self.list_frame = tk.Frame(content, bg=BG, padx=28)
        self.list_frame.grid(row=0, column=0, sticky="nsew")
        self.list_frame.columnconfigure(0, weight=1)
        self.list_frame.rowconfigure(0, weight=1)
        self._build_table(self.list_frame)

        self.chart_view = ChartView(content)
        self.chart_view.grid(row=0, column=0, sticky="nsew")

        self._switch_tab("list")

        # Status / action bar
        action = tk.Frame(main, bg=SURFACE, padx=28, pady=10)
        action.grid(row=4, column=0, sticky="ew")

        del_btn = tk.Button(action, text="🗑  Delete Selected",
            font=("Segoe UI", 10), bg="#3A1A2A", fg=ACCENT2,
            activebackground="#4A2030", relief="flat",
            cursor="hand2", padx=14, pady=5,
            command=self._delete_selected)
        del_btn.pack(side="left")

        imp_btn = tk.Button(action, text="📂  Import CSV",
            font=("Segoe UI", 10), bg="#152815", fg=GREEN,
            activebackground="#1E3A1E", relief="flat",
            cursor="hand2", padx=14, pady=5,
            command=self._import_csv)
        imp_btn.pack(side="left", padx=(8, 0))

        exp_btn = tk.Button(action, text="💾  Export CSV",
            font=("Segoe UI", 10), bg="#0F1E2A", fg=TEAL,
            activebackground="#162840", relief="flat",
            cursor="hand2", padx=14, pady=5,
            command=self._export_csv)
        exp_btn.pack(side="left", padx=(8, 0))

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(action, textvariable=self.status_var,
                 bg=SURFACE, fg=SUBTEXT, font=("Segoe UI", 9)).pack(side="right")

    def _build_table(self, parent):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Exp.Treeview",
            background=CARD, foreground=TEXT,
            fieldbackground=CARD, rowheight=38,
            font=("Segoe UI", 10), borderwidth=0)
        style.configure("Exp.Treeview.Heading",
            background=SURFACE, foreground=SUBTEXT,
            font=("Segoe UI", 9, "bold"), relief="flat", borderwidth=0)
        style.map("Exp.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", WHITE)])

        cols = ("date", "description", "category", "amount")
        self.tree = ttk.Treeview(parent, columns=cols, show="headings",
                                  style="Exp.Treeview", selectmode="browse")
        self.tree.heading("date",        text="📅  Date")
        self.tree.heading("description", text="📝  Description")
        self.tree.heading("category",    text="🏷️  Category")
        self.tree.heading("amount",      text="💰  Amount")
        self.tree.column("date",        width=130, anchor="center")
        self.tree.column("description", width=280, anchor="w")
        self.tree.column("category",    width=170, anchor="center")
        self.tree.column("amount",      width=130, anchor="e")
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.tag_configure("odd",  background="#181D28")
        self.tree.tag_configure("even", background=CARD)

        sb2 = ttk.Scrollbar(parent, orient="vertical", command=self.tree.yview)
        sb2.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=sb2.set)

    def _switch_tab(self, tab):
        self.active_tab.set(tab)
        self._style_tabs()
        if tab == "list":
            self.chart_view.grid_remove()
            self.list_frame.grid()
        else:
            self.list_frame.grid_remove()
            self.chart_view.grid()
            self.after(60, lambda: self.chart_view.draw(self.expenses))

    def _style_tabs(self):
        active = self.active_tab.get()
        for val in ("list", "chart"):
            btn = getattr(self, f"tab_btn_{val}")
            btn.config(bg=ACCENT if val == active else CARD,
                       fg=WHITE  if val == active else SUBTEXT)

    def _cat_menu(self, parent, row):
        style = ttk.Style()
        style.configure("Cat.TCombobox",
            fieldbackground=CARD, background=CARD,
            foreground=TEXT, arrowcolor=ACCENT,
            borderwidth=0, relief="flat")
        cb = ttk.Combobox(parent, textvariable=self.cat_var,
                           values=CATS, state="readonly",
                           style="Cat.TCombobox", font=("Segoe UI", 10))
        cb.grid(row=row, column=0, sticky="ew", pady=(2, 8), ipady=6)

    # ── LOGIC ────────────────────────────
    def _add_expense(self):
        desc = self.desc_var.get().strip()
        amt  = self.amt_var.get().strip()
        cat  = self.cat_var.get()
        date = self.date_var.get().strip()

        if not desc:
            self._flash("Description is required.", error=True); return
        try:
            amt_f = float(amt)
            if amt_f <= 0: raise ValueError
        except ValueError:
            self._flash("Enter a valid positive amount.", error=True); return
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            self._flash("Use YYYY-MM-DD date format.", error=True); return

        self.expenses.append({"desc": desc, "amount": amt_f, "category": cat, "date": date})
        save_data(self.expenses)
        self._clear_form()
        self._refresh()
        self._flash(f"Added ₹{amt_f:,.2f} – {desc}")

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            self._flash("Select a row to delete.", error=True); return
        idx = self.tree.index(sel[0])
        exp = list(reversed(self._filtered()))[idx]
        self.expenses.remove(exp)
        save_data(self.expenses)
        self._refresh()
        self._flash("Expense deleted.")

    def _filtered(self):
        q = self.search_var.get().strip().lower()
        if q in ("", "search expenses…"):
            return self.expenses
        return [e for e in self.expenses
                if q in e["desc"].lower() or q in e["category"].lower() or q in e["date"]]

    def _refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for i, e in enumerate(reversed(self._filtered())):
            tag = "odd" if i % 2 else "even"
            self.tree.insert("", "end", values=(
                e["date"], e["desc"], e["category"], f"₹ {e['amount']:,.2f}"
            ), tags=(tag,))
        self._update_stats()
        if self.active_tab.get() == "chart":
            self.after(60, lambda: self.chart_view.draw(self.expenses))

    def _update_stats(self):
        today_s = datetime.today().strftime("%Y-%m-%d")
        month_s = datetime.today().strftime("%Y-%m")
        total = sum(e["amount"] for e in self.expenses)
        month = sum(e["amount"] for e in self.expenses if e["date"].startswith(month_s))
        today = sum(e["amount"] for e in self.expenses if e["date"] == today_s)
        self.card_total.update(f"₹{total:,.0f}")
        self.card_month.update(f"₹{month:,.0f}")
        self.card_today.update(f"₹{today:,.0f}")
        self.card_entries.update(str(len(self.expenses)))
        self.status_var.set(f"{len(self.expenses)} total expense(s)")

    # ── CSV EXPORT ───────────────────────
    def _export_csv(self):
        if not self.expenses:
            self._flash("Nothing to export.", error=True); return
        default = f"expenses_{datetime.today().strftime('%Y%m%d')}.csv"
        path = filedialog.asksaveasfilename(
            title="Export Expenses as CSV",
            initialfile=default,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["date", "desc", "category", "amount"])
                writer.writeheader()
                for e in sorted(self.expenses, key=lambda x: x["date"]):
                    writer.writerow(e)
            self._flash(f"Exported {len(self.expenses)} records → {os.path.basename(path)}")
        except Exception as ex:
            self._flash(f"Export failed: {ex}", error=True)

    # ── CSV IMPORT ───────────────────────
    def _import_csv(self):
        path = filedialog.askopenfilename(
            title="Import Expenses from CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            added = 0
            skipped = 0
            with open(path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Normalise keys (handle both our export format and generic CSVs)
                    date = (row.get("date") or row.get("Date") or "").strip()
                    desc = (row.get("desc") or row.get("description") or
                            row.get("Description") or "").strip()
                    cat  = (row.get("category") or row.get("Category") or CATS[-1]).strip()
                    amt  = (row.get("amount") or row.get("Amount") or row.get("amt") or "0").strip()

                    # Validate
                    try:
                        datetime.strptime(date, "%Y-%m-%d")
                    except ValueError:
                        skipped += 1; continue
                    try:
                        amt_f = float(str(amt).replace(",", "").replace("₹", "").replace("$", ""))
                        if amt_f <= 0: raise ValueError
                    except ValueError:
                        skipped += 1; continue
                    if not desc:
                        skipped += 1; continue

                    # Match or default category
                    matched_cat = next((c for c in CATS if cat in c or c.split(" ", 1)[-1] == cat), CATS[-1])
                    self.expenses.append({"date": date, "desc": desc,
                                          "category": matched_cat, "amount": amt_f})
                    added += 1

            if added:
                save_data(self.expenses)
                self._refresh()
                msg = f"Imported {added} record(s)"
                if skipped:
                    msg += f" ({skipped} skipped)"
                self._flash(msg)
            else:
                self._flash(f"No valid rows found ({skipped} skipped).", error=True)
        except Exception as ex:
            self._flash(f"Import failed: {ex}", error=True)

    def _clear_form(self):
        self.desc_var.set(""); self.amt_var.set("")
        self.cat_var.set(CATS[0])
        self.date_var.set(datetime.today().strftime("%Y-%m-%d"))

    def _flash(self, msg, error=False):
        self.status_var.set(("⚠ " if error else "✓ ") + msg)


# ─────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────
class StatCard(tk.Frame):
    def __init__(self, parent, label, value, color, col):
        super().__init__(parent, bg=CARD, padx=18, pady=14,
                         highlightbackground=BORDER, highlightthickness=1)
        self.grid(row=0, column=col, sticky="ew", padx=(0, 12), pady=(0, 12))
        tk.Label(self, text=label, bg=CARD, fg=SUBTEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self._val = tk.Label(self, text=value, bg=CARD, fg=color,
                              font=("Courier New", 19, "bold"))
        self._val.pack(anchor="w", pady=(4, 0))
        tk.Frame(self, bg=color, height=3).pack(fill="x", side="bottom")

    def update(self, value):
        self._val.config(text=value)


def styled_entry(parent, var, row):
    e = tk.Entry(parent, textvariable=var, bg=CARD, fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=("Segoe UI", 11), bd=0,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=ACCENT)
    e.grid(row=row, column=0, sticky="ew", pady=(2, 8), ipady=8, padx=1)
    return e

def field_label(parent, text, row):
    tk.Label(parent, text=text, bg=SURFACE, fg=SUBTEXT,
             font=("Segoe UI", 8, "bold")).grid(row=row, column=0, sticky="w", pady=(8, 0))

def section_label(parent, text, row):
    tk.Label(parent, text=text, bg=SURFACE, fg=ACCENT,
             font=("Courier New", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(0, 6))

def divider(parent, row):
    tk.Frame(parent, bg=BORDER, height=1).grid(row=row, column=0, sticky="ew")

def _hover(btn, normal, hover):
    btn.bind("<Enter>", lambda _: btn.config(bg=hover))
    btn.bind("<Leave>", lambda _: btn.config(bg=normal))


# ─────────────────────────────────────────
if __name__ == "__main__":
    app = ExpenseTracker()
    app.mainloop()


