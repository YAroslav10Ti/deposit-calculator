import tkinter as tk
from tkinter import ttk, scrolledtext

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.ticker as ticker


class InputPanel(ttk.LabelFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="Параметры вклада", **kwargs)

        self.vars = {
            "amount": tk.StringVar(value="100000"),
            "rate": tk.StringVar(value="8.0"),
            "term": tk.StringVar(value="12"),
            "term_type": tk.StringVar(value="месяцев"),
            "capitalization": tk.StringVar(value="Ежемесячно"),
            "topup": tk.StringVar(value="0"),
            "include_tax": tk.BooleanVar(value=False),
            "compare_simple": tk.BooleanVar(value=True),
        }

        self.create_widgets()

    def create_widgets(self):
        self.columnconfigure(1, weight=1)

        self._add_label("Сумма вклада, ₽", 0)
        self.amount_entry = self._add_entry("amount", 0)

        self._add_label("Годовая ставка, %", 1)
        self.rate_entry = self._add_entry("rate", 1)

        self._add_label("Срок вклада", 2)
        term_frame = ttk.Frame(self)
        term_frame.grid(row=2, column=1, sticky="ew", padx=12, pady=8)
        term_frame.columnconfigure(0, weight=1)

        self.term_entry = ttk.Entry(term_frame, textvariable=self.vars["term"])
        self.term_entry.grid(row=0, column=0, sticky="ew")

        self.term_combo = ttk.Combobox(
            term_frame,
            textvariable=self.vars["term_type"],
            values=["месяцев", "лет"],
            state="readonly",
            width=10,
        )
        self.term_combo.grid(row=0, column=1, padx=(8, 0))

        self._add_label("Капитализация", 3)
        self.cap_combo = ttk.Combobox(
            self,
            textvariable=self.vars["capitalization"],
            values=["Ежемесячно", "Ежеквартально", "Раз в полгода", "Ежегодно"],
            state="readonly",
        )
        self.cap_combo.grid(row=3, column=1, sticky="ew", padx=12, pady=8)

        self._add_label("Пополнение в месяц, ₽", 4)
        self.topup_entry = self._add_entry("topup", 4)

        options = ttk.Frame(self)
        options.grid(row=5, column=0, columnspan=2, sticky="w", padx=12, pady=(14, 8))

        ttk.Checkbutton(
            options,
            text="Учитывать налог 13%",
            variable=self.vars["include_tax"],
        ).pack(anchor="w", pady=4)

        ttk.Checkbutton(
            options,
            text="Сравнить с простыми процентами",
            variable=self.vars["compare_simple"],
        ).pack(anchor="w", pady=4)

    def _add_label(self, text, row):
        ttk.Label(self, text=text).grid(row=row, column=0, sticky="w", padx=12, pady=8)

    def _add_entry(self, var_name, row):
        entry = ttk.Entry(self, textvariable=self.vars[var_name])
        entry.grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        return entry

    def get_values(self):
        try:
            amount = float(self.vars["amount"].get().replace(" ", "").replace(",", "."))
            rate = float(self.vars["rate"].get().replace(",", "."))
            term = int(self.vars["term"].get())
            topup = float(self.vars["topup"].get().replace(" ", "").replace(",", "."))

            if amount <= 0:
                raise ValueError("Сумма вклада должна быть больше нуля")
            if rate < 0:
                raise ValueError("Ставка не может быть отрицательной")
            if term <= 0:
                raise ValueError("Срок должен быть больше нуля")
            if topup < 0:
                raise ValueError("Пополнение не может быть отрицательным")

            return {
                "amount": amount,
                "rate": rate,
                "term": term,
                "term_type": self.vars["term_type"].get(),
                "capitalization": self.vars["capitalization"].get(),
                "topup": topup,
                "include_tax": self.vars["include_tax"].get(),
                "compare_simple": self.vars["compare_simple"].get(),
            }
        except ValueError as error:
            raise ValueError(f"Проверьте корректность данных: {error}") from error

    def reset(self):
        self.vars["amount"].set("100000")
        self.vars["rate"].set("8.0")
        self.vars["term"].set("12")
        self.vars["term_type"].set("месяцев")
        self.vars["capitalization"].set("Ежемесячно")
        self.vars["topup"].set("0")
        self.vars["include_tax"].set(False)
        self.vars["compare_simple"].set(True)


class ResultsDisplay(ttk.LabelFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="Результаты", **kwargs)
        self.create_widgets()

    def create_widgets(self):
        self.text_area = scrolledtext.ScrolledText(
            self,
            height=13,
            font=("Menlo", 12),
            bg="#ffffff",
            fg="#1f2937",
            relief="flat",
            wrap=tk.WORD,
            padx=14,
            pady=14,
        )
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.text_area.insert(tk.END, "Введите параметры и нажмите «Рассчитать».")
        self.text_area.configure(state=tk.DISABLED)

    def update_results(self, results_text):
        self.text_area.configure(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, results_text)
        self.text_area.configure(state=tk.DISABLED)

    def clear(self):
        self.update_results("Введите параметры и нажмите «Рассчитать».")


class ChartDisplay(ttk.LabelFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="График роста вклада", **kwargs)

        self.figure = Figure(figsize=(8, 4), dpi=100, facecolor="#ffffff")
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.clear()

    def plot(self, compound_data, simple_data=None, months=None):
        self.ax.clear()

        months_compound, amounts_compound = compound_data
        self.ax.plot(
            months_compound,
            amounts_compound,
            linewidth=2.5,
            marker="o",
            markersize=4,
            label="Сложные проценты",
        )

        if simple_data:
            months_simple, amounts_simple = simple_data
            self.ax.plot(
                months_simple,
                amounts_simple,
                linewidth=2,
                linestyle="--",
                marker="s",
                markersize=4,
                label="Простые проценты",
            )

        self.ax.set_title(f"Рост вклада за {months} мес.", fontsize=13, fontweight="bold")
        self.ax.set_xlabel("Месяцы")
        self.ax.set_ylabel("Сумма, ₽")
        self.ax.grid(True, linestyle="-", linewidth=0.4, alpha=0.35)
        self.ax.legend(loc="upper left")

        self.ax.yaxis.set_major_formatter(
            ticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " "))
        )

        self.figure.tight_layout()
        self.canvas.draw()

    def clear(self):
        self.ax.clear()
        self.ax.set_title("График появится после расчета", fontsize=13, fontweight="bold")
        self.ax.set_xlabel("Месяцы")
        self.ax.set_ylabel("Сумма, ₽")
        self.ax.grid(True, linestyle="-", linewidth=0.4, alpha=0.35)
        self.figure.tight_layout()
        self.canvas.draw()
