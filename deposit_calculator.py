import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from calculator_logic import (
    calculate_compound,
    calculate_simple,
    calculate_tax,
    get_capitalization_periods,
    format_currency,
)

from gui_components import InputPanel, ResultsDisplay, ChartDisplay


class ProfessionalDepositCalculator:
    def __init__(self, root):
        self.root = root

        self.setup_window()
        self.setup_styles()
        self.create_widgets()
        self.center_window()

    def setup_window(self):
        self.root.title("Калькулятор доходности вклада")
        self.root.geometry("1180x760")
        self.root.minsize(1000, 680)
        self.root.configure(bg="#eef2f7")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", font=("Arial", 11), background="#eef2f7", foreground="#1f2937")
        style.configure("TFrame", background="#eef2f7")
        style.configure("TLabelframe", background="#ffffff", borderwidth=1, relief="solid")
        style.configure(
            "TLabelframe.Label",
            font=("Arial", 12, "bold"),
            foreground="#111827",
            background="#eef2f7",
        )
        style.configure("TLabel", background="#ffffff", foreground="#374151")
        style.configure("TEntry", padding=8)
        style.configure("TCombobox", padding=6)

        style.configure(
            "Primary.TButton",
            font=("Arial", 11, "bold"),
            padding=(16, 10),
            background="#2563eb",
            foreground="white",
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])

        style.configure(
            "Secondary.TButton",
            font=("Arial", 11),
            padding=(16, 10),
            background="#e5e7eb",
            foreground="#111827",
            borderwidth=0,
        )
        style.map("Secondary.TButton", background=[("active", "#d1d5db")])

    def create_widgets(self):
        header = tk.Frame(self.root, bg="#111827", height=72)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        title = tk.Label(
            header,
            text="Калькулятор доходности вклада",
            bg="#111827",
            fg="white",
            font=("Arial", 20, "bold"),
        )
        title.pack(side=tk.LEFT, padx=24)

        subtitle = tk.Label(
            header,
            text="сложный процент, капитализация, пополнения и график",
            bg="#111827",
            fg="#cbd5e1",
            font=("Arial", 11),
        )
        subtitle.pack(side=tk.LEFT, padx=(0, 24), pady=(8, 0))

        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=18, pady=18)

        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)

        left_panel = ttk.Frame(main)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left_panel.rowconfigure(0, weight=1)

        right_panel = ttk.Frame(main)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.rowconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)
        right_panel.columnconfigure(0, weight=1)

        self.input_panel = InputPanel(left_panel, padding=12)
        self.input_panel.grid(row=0, column=0, sticky="nsew")

        button_frame = ttk.Frame(left_panel)
        button_frame.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)

        ttk.Button(
            button_frame,
            text="Рассчитать",
            style="Primary.TButton",
            command=self.calculate,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="Сброс",
            style="Secondary.TButton",
            command=self.reset,
        ).grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.results_display = ResultsDisplay(right_panel, padding=10)
        self.results_display.grid(row=0, column=0, sticky="nsew", pady=(0, 14))

        self.chart_display = ChartDisplay(right_panel, padding=10)
        self.chart_display.grid(row=1, column=0, sticky="nsew")

    def calculate(self):
        try:
            values = self.input_panel.get_values()

            months = values["term"] * 12 if values["term_type"] == "лет" else values["term"]

            cap_map = get_capitalization_periods()
            cap_months = cap_map.get(values["capitalization"], 1)

            compound_result = calculate_compound(
                values["amount"],
                values["rate"],
                months,
                cap_months,
                values["topup"],
            )

            simple_result = None
            if values["compare_simple"]:
                simple_result = calculate_simple(
                    values["amount"],
                    values["rate"],
                    months,
                    values["topup"],
                )

            tax_amount = 0
            if values["include_tax"]:
                tax_amount = calculate_tax(compound_result["total_interest"])
                compound_result["final_amount"] -= tax_amount
                compound_result["total_interest"] -= tax_amount

            self.update_results(compound_result, simple_result, tax_amount, months)
            self.update_chart(compound_result, simple_result, months)

        except ValueError as error:
            messagebox.showerror("Ошибка ввода", str(error))
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось выполнить расчет: {error}")

    def update_results(self, compound_result, simple_result, tax_amount, months):
        profitability = compound_result["total_interest"] / compound_result["initial"] * 100

        rows = [
            f"Дата расчета: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
            "",
            "ОСНОВНЫЕ РЕЗУЛЬТАТЫ",
            "-" * 42,
            f"Начальная сумма:          {format_currency(compound_result['initial'])} ₽",
            f"Итоговая сумма:          {format_currency(compound_result['final_amount'])} ₽",
            f"Начисленные проценты:    {format_currency(compound_result['total_interest'])} ₽",
            f"Доходность:              {profitability:.2f}%",
            f"Эффективная ставка:      {compound_result['effective_rate']:.2f}%",
            f"Срок вклада:             {months} мес.",
            "",
        ]

        if tax_amount > 0:
            rows.extend([
                "НАЛОГ",
                "-" * 42,
                f"Удержанный налог:        {format_currency(tax_amount)} ₽",
                "",
            ])

        if simple_result:
            advantage = compound_result["final_amount"] - simple_result["final_amount"]
            rows.extend([
                "СРАВНЕНИЕ",
                "-" * 42,
                f"Сложные проценты:        {format_currency(compound_result['final_amount'])} ₽",
                f"Простые проценты:        {format_currency(simple_result['final_amount'])} ₽",
                f"Выгода капитализации:    {format_currency(advantage)} ₽",
                "",
            ])

        rows.extend([
            "ПРИМЕЧАНИЕ",
            "-" * 42,
            "Расчет является учебным и демонстрационным.",
            "Для реальных вкладов условия банка могут отличаться.",
        ])

        self.results_display.update_results("\n".join(rows))

    def update_chart(self, compound_result, simple_result, months):
        simple_data = simple_result["graph_data"] if simple_result else None
        self.chart_display.plot(compound_result["graph_data"], simple_data, months)

    def reset(self):
        self.input_panel.reset()
        self.results_display.clear()
        self.chart_display.clear()

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")


def main():
    root = tk.Tk()
    ProfessionalDepositCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
