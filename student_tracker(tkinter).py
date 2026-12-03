from tkinter import *
from tkinter import ttk, messagebox
import mysql.connector
import hashlib
import calendar
from datetime import date

# =========================================================
# DATABASE CONNECTION
# =========================================================

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="abdul@2006",  # Change this to your MySQL password
        database="student_budget_app"
    )


def run_query(query, values=None, fetch=False):
    con = connect_db()
    cur = con.cursor()
    try:
        cur.execute(query, values or ())
        if fetch:
            return cur.fetchall()
        con.commit()
        return True
    finally:
        cur.close()
        con.close()


# =========================================================
# THEME
# =========================================================

BG = "#F3F5F9"
SIDEBAR = "#101B32"
SIDEBAR_ACTIVE = "#263F68"
WHITE = "#FFFFFF"
TEXT = "#202B3C"
MUTED = "#8993A5"
GREEN = "#19B486"
RED = "#E35D68"
PURPLE = "#6965E9"
BLUE = "#3478D4"
BORDER = "#E8ECF2"

root = Tk()
root.title("Student Budget Tracker")
root.geometry("1350x780")
root.minsize(1100, 680)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview", background=WHITE, foreground=TEXT,
    rowheight=30, fieldbackground=WHITE, font=("Segoe UI", 10)
)
style.configure(
    "Treeview.Heading", background="#E9EEF5",
    foreground=TEXT, font=("Segoe UI", 9, "bold"), padding=9
)
style.map("Treeview", background=[("selected", "#DCE8FA")])

# =========================================================
# MAIN LAYOUT
# =========================================================

sidebar = Frame(root, bg=SIDEBAR, width=220)
sidebar.pack(side=LEFT, fill=Y)
sidebar.pack_propagate(False)

main_area = Frame(root, bg=BG)
main_area.pack(side=LEFT, fill=BOTH, expand=True)

header = Frame(main_area, bg=WHITE, height=65)
header.pack(fill=X)
header.pack_propagate(False)

content = Frame(main_area, bg=BG)
content.pack(fill=BOTH, expand=True, padx=24, pady=20)

header_title = Label(
    header, text="Dashboard", font=("Segoe UI", 20, "bold"),
    bg=WHITE, fg=TEXT
)
header_title.pack(side=LEFT, padx=25)

Label(
    header, text="STUDENT BUDGET TRACKER",
    font=("Segoe UI", 9, "bold"), bg=WHITE, fg=MUTED
).pack(side=RIGHT, padx=25)

# =========================================================
# TABLE CONFIGURATION
# The database keeps IDs as keys. The UI displays names.
# Student name dropdowns map back to users.user_id.
# =========================================================

TABLES = {
    "Users": {
        "table": "users", "pk": "user_id",
        "fields": [
            ("Full Name", "full_name", "text"),
            ("Username", "username", "text"),
            ("Password", "password_hash", "password"),
            ("Email", "email", "text"),
            ("Phone", "phone", "text"),
            ("College", "college_name", "text"),
            ("Role", "role", "text")
        ],
        "select": """SELECT user_id, full_name, username, email,
                     phone, college_name, role FROM users""",
        "columns": [
            ("User ID", "user_id"), ("Full Name", "full_name"),
            ("Username", "username"), ("Email", "email"),
            ("Phone", "phone"), ("College", "college_name"),
            ("Role", "role")
        ]
    },

    "Categories": {
        "table": "categories", "pk": "category_id",
        "fields": [
            ("Category Name", "category_name", "text"),
            ("Description", "description", "text")
        ],
        "select": """SELECT category_id, category_name, description
                     FROM categories""",
        "columns": [
            ("Category ID", "category_id"),
            ("Category Name", "category_name"),
            ("Description", "description")
        ]
    },

    "Budgets": {
        "table": "budgets", "pk": "budget_id",
        "fields": [
            ("Student Name", "student_id", "student"),
            ("Budget Name", "budget_name", "text"),
            ("Budget Month (YYYY-MM-DD)", "budget_month", "text"),
            ("Budget Amount", "budget_amount", "text")
        ],
        "select": """SELECT b.budget_id, b.student_id, u.full_name,
                     b.budget_name, b.budget_month, b.budget_amount
                     FROM budgets b
                     LEFT JOIN users u ON u.user_id = b.student_id""",
        "columns": [
            ("Budget ID", "budget_id"), ("Student ID", "student_id"),
            ("Student Name", "full_name"), ("Budget Name", "budget_name"),
            ("Budget Month", "budget_month"),
            ("Budget Amount", "budget_amount")
        ]
    },

    "Expenses": {
        "table": "expenses", "pk": "expense_id",
        "fields": [
            ("Student Name", "student_id", "student"),
            ("Category Name", "category_id", "category"),
            ("Expense Name", "expense_name", "text"),
            ("Amount", "amount", "text"),
            ("Expense Date (YYYY-MM-DD)", "expense_date", "text"),
            ("Payment Method", "payment_method", "text"),
            ("Description", "description", "text")
        ],
        # budget_id is intentionally excluded from the UI.
        # The DB column is left untouched so existing records are preserved.
        "select": """SELECT e.expense_id, e.student_id, e.category_id,
                     u.full_name, c.category_name, e.expense_name,
                     e.amount, e.expense_date, e.payment_method,
                     e.description
                     FROM expenses e
                     LEFT JOIN users u ON u.user_id = e.student_id
                     LEFT JOIN categories c ON c.category_id = e.category_id""",
        "columns": [
            ("Expense ID", "expense_id"),
            ("Student Name", "full_name"),
            ("Category Name", "category_name"),
            ("Expense Name", "expense_name"), ("Amount", "amount"),
            ("Expense Date", "expense_date"),
            ("Payment Method", "payment_method"),
            ("Description", "description")
        ]
    },

    "Income": {
        "table": "income", "pk": "income_id",
        "fields": [
            ("Student Name", "student_id", "student"),
            ("Income Source", "income_source", "text"),
            ("Amount", "amount", "text"),
            ("Income Date (YYYY-MM-DD)", "income_date", "text"),
            ("Description", "description", "text")
        ],
        # Income ID is not displayed; the row is still updated/deleted
        # internally using income_id.
        "select": """SELECT i.income_id, i.student_id, u.full_name,
                     i.income_source, i.amount, i.income_date, i.description
                     FROM income i
                     LEFT JOIN users u ON u.user_id = i.student_id""",
        "columns": [
            ("Student Name", "full_name"),
            ("Income Source", "income_source"), ("Amount", "amount"),
            ("Income Date", "income_date"), ("Description", "description")
        ]
    },

    "Savings": {
        "table": "savings", "pk": "saving_id",
        "fields": [
            ("Student Name", "student_id", "student"),
            ("Saving Goal", "saving_goal", "text"),
            ("Target Amount", "target_amount", "text"),
            ("Saved Amount", "saved_amount", "text"),
            ("Target Date (YYYY-MM-DD)", "target_date", "text")
        ],
        "select": """SELECT s.saving_id, s.student_id, u.full_name,
                     s.saving_goal, s.target_amount, s.saved_amount,
                     s.target_date
                     FROM savings s
                     LEFT JOIN users u ON u.user_id = s.student_id""",
        "columns": [
            ("Student ID", "student_id"), ("Student Name", "full_name"),
            ("Saving Goal", "saving_goal"),
            ("Target Amount", "target_amount"),
            ("Saved Amount", "saved_amount"), ("Target Date", "target_date")
        ]
    }
}

# =========================================================
# DROPDOWN LOOKUPS
# =========================================================

def get_lookup(kind):
    if kind == "student":
        rows = run_query(
            "SELECT user_id, full_name FROM users ORDER BY full_name",
            fetch=True
        )
    elif kind == "category":
        rows = run_query(
            "SELECT category_id, category_name FROM categories "
            "ORDER BY category_name",
            fetch=True
        )
    else:
        return [], {}, {}

    # Names are shown in the form. ID is retained internally.
    names = [str(row[1]) for row in rows]
    name_to_id = {str(row[1]): row[0] for row in rows}
    id_to_name = {str(row[0]): str(row[1]) for row in rows}
    return names, name_to_id, id_to_name


# =========================================================
# DASHBOARD CARDS AND CHARTS
# =========================================================

def create_card(parent, title, value, color, subtitle):
    card = Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=1
    )
    Label(
        card, text=title, font=("Segoe UI", 9, "bold"),
        bg=WHITE, fg=MUTED
    ).pack(anchor="w", padx=15, pady=(14, 6))
    Label(
        card, text=value, font=("Segoe UI", 19, "bold"),
        bg=WHITE, fg=color
    ).pack(anchor="w", padx=15)
    Label(
        card, text=subtitle, font=("Segoe UI", 8),
        bg=WHITE, fg=MUTED
    ).pack(anchor="w", padx=15, pady=(5, 13))
    return card


def draw_bar_chart(canvas, income_data, expense_data, labels):
    canvas.delete("all")
    width = max(canvas.winfo_width(), 300)
    height = max(canvas.winfo_height(), 200)
    left, top, bottom = 48, 18, height - 38
    max_value = max(income_data + expense_data + [1]) * 1.2

    for i in range(5):
        y = bottom - (bottom - top) * i / 4
        canvas.create_line(left, y, width - 12, y, fill="#EDF0F5")
        canvas.create_text(
            24, y, text=f"{int(max_value*i/4)}",
            fill=MUTED, font=("Segoe UI", 8)
        )

    group_width = (width - left - 20) / max(len(labels), 1)
    for i, label in enumerate(labels):
        center = left + group_width * (i + 0.5)
        h1 = income_data[i] / max_value * (bottom - top)
        h2 = expense_data[i] / max_value * (bottom - top)
        canvas.create_rectangle(
            center-18, bottom-h1, center-3, bottom,
            fill=GREEN, outline=""
        )
        canvas.create_rectangle(
            center+3, bottom-h2, center+18, bottom,
            fill=PURPLE, outline=""
        )
        canvas.create_text(
            center, bottom+17, text=label,
            fill=MUTED, font=("Segoe UI", 8)
        )


def draw_donut_chart(canvas, rows):
    canvas.delete("all")
    width = max(canvas.winfo_width(), 250)
    height = max(canvas.winfo_height(), 190)
    total = sum(float(r[1] or 0) for r in rows)

    if total <= 0:
        canvas.create_text(
            width//2, height//2, text="No expense data",
            fill=MUTED, font=("Segoe UI", 10)
        )
        return

    colors = [
        "#6965E9", "#19B486", "#3478D4", "#F1A340",
        "#E35D68", "#23B8C7", "#A3C94A", "#9B59B6"
    ]
    size = min(width-30, height-20, 180)
    x, y = (width-size)/2, (height-size)/2
    start = 0

    for i, row in enumerate(rows):
        extent = float(row[1] or 0) / total * 360
        canvas.create_arc(
            x, y, x+size, y+size, start=start, extent=extent,
            fill=colors[i % len(colors)], outline=WHITE, width=2
        )
        start += extent

    inner = size * 0.56
    canvas.create_oval(
        x+(size-inner)/2, y+(size-inner)/2,
        x+(size+inner)/2, y+(size+inner)/2,
        fill=WHITE, outline=WHITE
    )
    canvas.create_text(
        width//2, height//2-5,
        text="₹"+format(total, ",.0f"),
        font=("Segoe UI", 12, "bold"), fill=TEXT
    )
    canvas.create_text(
        width//2, height//2+14,
        text="Total Spending", font=("Segoe UI", 8), fill=MUTED
    )


def show_dashboard():
    clear_content()

    Label(
        content, text="Financial Overview",
        font=("Segoe UI", 20, "bold"), bg=BG, fg=TEXT
    ).pack(anchor="w")
    Label(
        content, text="Your financial overview at a glance",
        font=("Segoe UI", 9), bg=BG, fg=MUTED
    ).pack(anchor="w", pady=(3, 16))

    try:
        budget = float(run_query(
            "SELECT COALESCE(SUM(budget_amount),0) FROM budgets",
            fetch=True
        )[0][0])
        expense = float(run_query(
            "SELECT COALESCE(SUM(amount),0) FROM expenses",
            fetch=True
        )[0][0])
        income = float(run_query(
            "SELECT COALESCE(SUM(amount),0) FROM income",
            fetch=True
        )[0][0])
        savings = float(run_query(
            "SELECT COALESCE(SUM(saved_amount),0) FROM savings",
            fetch=True
        )[0][0])
        savings_rate = savings / income * 100 if income else 0

        cards_frame = Frame(content, bg=BG)
        cards_frame.pack(fill=X, pady=(0, 16))
        card_data = [
            ("TOTAL BUDGET", "₹ "+format(budget, ",.2f"), BLUE, "Allocated budget"),
            ("SPENDING", "₹ "+format(expense, ",.2f"), RED, "Total expenses"),
            ("INCOME", "₹ "+format(income, ",.2f"), GREEN, "Total income"),
            ("SAVINGS RATE", f"{savings_rate:.2f}%", PURPLE, "Based on total income")
        ]
        for i, item in enumerate(card_data):
            card = create_card(cards_frame, *item)
            card.grid(row=0, column=i, sticky="nsew", padx=5)
            cards_frame.columnconfigure(i, weight=1)

        charts = Frame(content, bg=BG)
        charts.pack(fill=BOTH, expand=True)

        left = Frame(
            charts, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        left.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 9))

        right = Frame(
            charts, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        right.pack(side=RIGHT, fill=BOTH, expand=True)

        Label(
            left, text="Monthly Income vs Expenses",
            font=("Segoe UI", 11, "bold"), bg=WHITE, fg=TEXT
        ).pack(anchor="w", padx=15, pady=(15, 2))
        Label(
            left, text="Last 6 months",
            font=("Segoe UI", 8), bg=WHITE, fg=MUTED
        ).pack(anchor="w", padx=15)

        today = date.today()
        month_pairs = []
        for back in range(5, -1, -1):
            m = today.month - back
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            month_pairs.append((y, m))

        income_values, expense_values, labels = [], [], []
        for year, month in month_pairs:
            first = f"{year}-{month:02d}-01"
            last = f"{year}-{month:02d}-{calendar.monthrange(year, month)[1]}"
            inc = run_query(
                "SELECT COALESCE(SUM(amount),0) FROM income "
                "WHERE income_date BETWEEN %s AND %s",
                (first, last), True
            )[0][0]
            exp = run_query(
                "SELECT COALESCE(SUM(amount),0) FROM expenses "
                "WHERE expense_date BETWEEN %s AND %s",
                (first, last), True
            )[0][0]
            income_values.append(float(inc or 0))
            expense_values.append(float(exp or 0))
            labels.append(calendar.month_abbr[month])

        bar = Canvas(left, bg=WHITE, highlightthickness=0, height=260)
        bar.pack(fill=BOTH, expand=True, padx=8, pady=8)
        bar.bind(
            "<Configure>",
            lambda event: draw_bar_chart(
                bar, income_values, expense_values, labels
            )
        )
        legend = Frame(left, bg=WHITE)
        legend.pack(pady=(0, 10))
        Label(
            legend, text="■ Income", fg=GREEN, bg=WHITE,
            font=("Segoe UI", 8, "bold")
        ).pack(side=LEFT, padx=8)
        Label(
            legend, text="■ Expenses", fg=PURPLE, bg=WHITE,
            font=("Segoe UI", 8, "bold")
        ).pack(side=LEFT, padx=8)

        Label(
            right, text="Spending by Category",
            font=("Segoe UI", 11, "bold"), bg=WHITE, fg=TEXT
        ).pack(anchor="w", padx=15, pady=(15, 2))
        Label(
            right, text="Expense distribution",
            font=("Segoe UI", 8), bg=WHITE, fg=MUTED
        ).pack(anchor="w", padx=15)

        category_rows = run_query(
            """SELECT c.category_name, SUM(e.amount)
               FROM expenses e
               JOIN categories c ON c.category_id=e.category_id
               GROUP BY c.category_name
               ORDER BY SUM(e.amount) DESC""",
            fetch=True
        )
        donut = Canvas(right, bg=WHITE, highlightthickness=0, height=220)
        donut.pack(fill=BOTH, expand=True, padx=5)
        donut.bind(
            "<Configure>",
            lambda event: draw_donut_chart(donut, category_rows)
        )

        palette = [
            "#6965E9", "#19B486", "#3478D4", "#F1A340",
            "#E35D68", "#23B8C7", "#A3C94A", "#9B59B6"
        ]
        legend_box = Frame(right, bg=WHITE)
        legend_box.pack(fill=X, padx=15, pady=8)
        for i, row in enumerate(category_rows[:8]):
            Label(
                legend_box, text="● "+str(row[0]),
                bg=WHITE, fg=palette[i % len(palette)],
                font=("Segoe UI", 8)
            ).pack(anchor="w")

        if not category_rows:
            Label(
                legend_box, text="No category expenses available",
                bg=WHITE, fg=MUTED
            ).pack()

    except Exception as error:
        messagebox.showerror("Dashboard Error", str(error))


# =========================================================
# CRUD MANAGER
# =========================================================

def create_manager(parent, config):
    clear_content_local = parent.winfo_children()
    for widget in clear_content_local:
        widget.destroy()

    table = config["table"]
    pk = config["pk"]
    fields = config["fields"]
    entries = {}
    lookups = {}
    row_ids = {}

    Label(
        parent, text=table.upper()+" MANAGEMENT",
        font=("Segoe UI", 19, "bold"), bg=BG, fg=TEXT
    ).pack(anchor="w", pady=(0, 14))

    form = Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=1
    )
    form.pack(fill=X, pady=(0, 14))

    for i, (label, column, kind) in enumerate(fields):
        row, col = (i // 3) * 2, (i % 3) * 2

        Label(
            form, text=label, font=("Segoe UI", 9, "bold"),
            bg=WHITE, fg=TEXT
        ).grid(row=row, column=col, padx=12, pady=(10, 3), sticky="w")

        if kind in ("student", "category"):
            names, name_to_id, id_to_name = get_lookup(kind)
            lookups[column] = (name_to_id, id_to_name)
            widget = ttk.Combobox(
                form, values=names, state="readonly", width=22,
                font=("Segoe UI", 9)
            )
        else:
            widget = Entry(
                form, width=24, font=("Segoe UI", 9),
                relief=SOLID, bd=1, show="*" if kind == "password" else ""
            )

        widget.grid(
            row=row+1, column=col, padx=12, pady=(0, 10), sticky="ew"
        )
        entries[column] = widget

    table_frame = Frame(parent, bg=WHITE)
    table_frame.pack(fill=BOTH, expand=True)

    visible_keys = [key for label, key in config["columns"]]
    tree = ttk.Treeview(
        table_frame, columns=visible_keys, show="headings", height=10
    )
    yscroll = ttk.Scrollbar(
        table_frame, orient=VERTICAL, command=tree.yview
    )
    xscroll = ttk.Scrollbar(
        table_frame, orient=HORIZONTAL, command=tree.xview
    )
    tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

    for label, key in config["columns"]:
        tree.heading(key, text=label.upper())
        tree.column(key, width=135, minwidth=90)

    tree.pack(side=TOP, fill=BOTH, expand=True)
    xscroll.pack(side=BOTTOM, fill=X)
    yscroll.pack(side=RIGHT, fill=Y)

    def refresh():
        tree.delete(*tree.get_children())
        row_ids.clear()
        try:
            records = run_query(config["select"], fetch=True)
            for record in records:
                # First selected column is always the table's primary key.
                record_id = record[0]
                values_by_key = {}
                # Map SQL result fields to the displayed columns.
                # The configuration's SELECT order is documented below.
                if table == "users":
                    keys = ["user_id", "full_name", "username", "email",
                            "phone", "college_name", "role"]
                elif table == "categories":
                    keys = ["category_id", "category_name", "description"]
                elif table == "budgets":
                    keys = ["budget_id", "student_id", "full_name",
                            "budget_name", "budget_month", "budget_amount"]
                elif table == "expenses":
                    keys = ["expense_id", "student_id", "category_id",
                            "full_name", "category_name", "expense_name",
                            "amount", "expense_date", "payment_method",
                            "description"]
                elif table == "income":
                    keys = ["income_id", "student_id", "full_name",
                            "income_source", "amount", "income_date",
                            "description"]
                else:
                    keys = ["saving_id", "student_id", "full_name",
                            "saving_goal", "target_amount", "saved_amount",
                            "target_date"]

                values_by_key = dict(zip(keys, record))
                display_values = [values_by_key.get(k) for k in visible_keys]
                item = tree.insert("", END, values=display_values)
                row_ids[item] = record_id
        except Exception as error:
            messagebox.showerror("Refresh Error", str(error))

    def clear():
        for widget in entries.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, END)
        tree.selection_remove(tree.selection())

    def selected_record_id():
        selected = tree.focus()
        return row_ids.get(selected) if selected else None

    def get_values():
        values = []
        for label, column, kind in fields:
            raw = entries[column].get().strip()

            if kind in ("student", "category"):
                name_to_id, _ = lookups[column]
                if not raw or raw not in name_to_id:
                    raise ValueError("Please select a valid "+label)
                value = name_to_id[raw]
            else:
                value = raw

            if column == "password_hash" and value:
                value = hashlib.sha256(value.encode()).hexdigest()

            if value == "":
                if column in (
                    "description", "phone", "college_name",
                    "target_date", "saved_amount"
                ):
                    value = None
                elif column == "password_hash":
                    value = None
                else:
                    raise ValueError(label+" is required")

            values.append(value)
        return values

    def add():
        try:
            values = get_values()
            if table == "users" and not values[2]:
                raise ValueError("Password is required")

            db_columns = [column for label, column, kind in fields]
            query = (
                f"INSERT INTO {table} ({', '.join(db_columns)}) VALUES "
                f"({', '.join(['%s'] * len(values))})"
            )
            run_query(query, tuple(values))
            messagebox.showinfo("Success", "Record added successfully!")
            clear()
            refresh()
        except Exception as error:
            messagebox.showerror("Add Error", str(error))

    def select_record(event=None):
        record_id = selected_record_id()
        if record_id is None:
            return
        try:
            db_columns = [column for label, column, kind in fields]
            record = run_query(
                f"SELECT {', '.join(db_columns)} FROM {table} "
                f"WHERE {pk}=%s",
                (record_id,), True
            )
            if not record:
                return
            record = record[0]

            for (label, column, kind), value in zip(fields, record):
                widget = entries[column]
                if kind in ("student", "category"):
                    _, id_to_name = lookups[column]
                    widget.set(id_to_name.get(str(value), ""))
                else:
                    widget.delete(0, END)
                    # Never load an existing password hash into the form.
                    if column != "password_hash" and value is not None:
                        widget.insert(0, str(value))
        except Exception as error:
            messagebox.showerror("Selection Error", str(error))

    def update():
        record_id = selected_record_id()
        if record_id is None:
            messagebox.showwarning("Warning", "Select a record first")
            return
        try:
            values = get_values()
            db_columns = [column for label, column, kind in fields]

            # Blank password means keep the existing password hash.
            if table == "users" and values[2] is None:
                db_columns.remove("password_hash")
                values.pop(2)

            query = (
                f"UPDATE {table} SET "+
                ", ".join(column+"=%s" for column in db_columns)+
                f" WHERE {pk}=%s"
            )
            values.append(record_id)
            run_query(query, tuple(values))
            messagebox.showinfo("Success", "Record updated successfully!")
            clear()
            refresh()
        except Exception as error:
            messagebox.showerror("Update Error", str(error))

    def delete():
        record_id = selected_record_id()
        if record_id is None:
            messagebox.showwarning("Warning", "Select a record first")
            return
        if messagebox.askyesno("Confirm", "Delete this record?"):
            try:
                run_query(
                    f"DELETE FROM {table} WHERE {pk}=%s",
                    (record_id,)
                )
                messagebox.showinfo("Success", "Record deleted!")
                clear()
                refresh()
            except Exception as error:
                messagebox.showerror("Delete Error", str(error))

    tree.bind("<<TreeviewSelect>>", select_record)

    buttons = Frame(parent, bg=BG)
    buttons.pack(fill=X, pady=11)

    for title, color, command in [
        ("ADD", GREEN, add),
        ("UPDATE", BLUE, update),
        ("DELETE", RED, delete),
        ("CLEAR", "#65758B", clear),
        ("REFRESH", PURPLE, refresh)
    ]:
        Button(
            buttons, text=title, command=command,
            bg=color, fg=WHITE, relief=FLAT,
            font=("Segoe UI", 9, "bold"),
            padx=15, pady=8, cursor="hand2"
        ).pack(side=LEFT, padx=5)

    refresh()


# =========================================================
# REPORTS
# =========================================================

def create_report(parent, title, query, columns):
    for widget in parent.winfo_children():
        widget.destroy()

    Label(
        parent, text=title, font=("Segoe UI", 19, "bold"),
        bg=BG, fg=TEXT
    ).pack(anchor="w", pady=(0, 15))

    frame = Frame(parent, bg=WHITE)
    frame.pack(fill=BOTH, expand=True)

    tree = ttk.Treeview(frame, columns=columns, show="headings")
    scroll = ttk.Scrollbar(frame, orient=VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)

    for col in columns:
        tree.heading(col, text=col.upper())
        tree.column(col, width=150)

    tree.pack(side=LEFT, fill=BOTH, expand=True)
    scroll.pack(side=RIGHT, fill=Y)

    def refresh():
        tree.delete(*tree.get_children())
        try:
            for record in run_query(query, fetch=True):
                tree.insert("", END, values=record)
        except Exception as error:
            messagebox.showerror("Report Error", str(error))

    Button(
        parent, text="REFRESH REPORT", command=refresh,
        bg=BLUE, fg=WHITE, relief=FLAT,
        font=("Segoe UI", 9, "bold"), padx=16, pady=8
    ).pack(anchor="w", pady=12)
    refresh()


# =========================================================
# NAVIGATION
# =========================================================

def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


nav_buttons = {}

def navigate(page):
    header_title.config(text=page)
    for name, button in nav_buttons.items():
        button.config(
            bg=SIDEBAR_ACTIVE if name == page else SIDEBAR,
            fg=WHITE if name == page else "#AAB6CC"
        )

    clear_content()

    if page == "Dashboard":
        show_dashboard()
    elif page in TABLES:
        create_manager(content, TABLES[page])
    elif page == "Notifications":
        create_report(
            content, "Budget Notifications",
            """SELECT notification_id, student_id, budget_id,
               alert_type, message, is_read, created_at
               FROM notifications""",
            ("ID", "Student ID", "Budget ID", "Alert",
             "Message", "Read", "Created")
        )
    elif page == "Monthly Reports":
        create_report(
            content, "Monthly Expense Report",
            "SELECT * FROM monthly_expense_report",
            ("Student ID", "Name", "Month", "Expenses", "Transactions")
        )
    elif page == "Category Reports":
        create_report(
            content, "Category-wise Report",
            "SELECT * FROM category_expense_report",
            ("Student ID", "Category", "Amount", "Transactions")
        )
    elif page == "Budget Status":
        create_report(
            content, "Budget Status Report",
            "SELECT * FROM budget_status",
            ("Budget ID", "Student ID", "Name", "Month",
             "Budget", "Spent", "Remaining", "Status")
        )


# =========================================================
# SIDEBAR
# =========================================================

Label(
    sidebar, text="◈  Finance Dash",
    font=("Segoe UI", 18, "bold"), bg=SIDEBAR, fg=WHITE
).pack(anchor="w", padx=18, pady=(28, 35))

Label(
    sidebar, text="MAIN MENU", font=("Segoe UI", 8, "bold"),
    bg=SIDEBAR, fg="#687A98"
).pack(anchor="w", padx=20, pady=(0, 10))

navigation = [
    ("▦", "Dashboard"),
    ("♙", "Users"),
    ("▤", "Categories"),
    ("▣", "Budgets"),
    ("↗", "Expenses"),
    ("↘", "Income"),
    ("◇", "Savings"),
    ("◷", "Notifications"),
    ("▥", "Monthly Reports"),
    ("◉", "Category Reports"),
    ("▤", "Budget Status")
]

for icon, name in navigation:
    button = Button(
        sidebar, text=f"  {icon}    {name}",
        font=("Segoe UI", 9), bg=SIDEBAR, fg="#AAB6CC",
        activebackground=SIDEBAR_ACTIVE, activeforeground=WHITE,
        relief=FLAT, bd=0, anchor="w", padx=12, pady=10,
        cursor="hand2", command=lambda p=name: navigate(p)
    )
    button.pack(fill=X, padx=9, pady=2)
    nav_buttons[name] = button

Frame(sidebar, bg="#34435C", height=1).pack(
    fill=X, side=BOTTOM, padx=15, pady=15
)
Label(
    sidebar, text="Student Budget Tracker\nVersion 2.1",
    font=("Segoe UI", 8), bg=SIDEBAR, fg="#7F8DA5"
).pack(side=BOTTOM, pady=(0, 18))

# =========================================================
# START
# =========================================================

navigate("Dashboard")
root.mainloop()
