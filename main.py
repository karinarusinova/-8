import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class WeatherDiary:
    DEFAULT_FILE = "weather.json"

    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.records = []
        self._autoload()
        self._setup_ui()

    def _autoload(self):
        try:
            with open(self.DEFAULT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                return
            valid = []
            for item in data:
                if not all(k in item for k in ("date", "temperature", "description", "precipitation")):
                    continue
                if not self._validate_date(item["date"]):
                    continue
                if not isinstance(item["temperature"], (int, float)):
                    continue
                if not item["description"].strip():
                    continue
                valid.append({
                    "date": item["date"],
                    "temperature": float(item["temperature"]),
                    "description": item["description"].strip(),
                    "precipitation": bool(item["precipitation"])
                })
            self.records = valid
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            self.records = []

    def _autosave(self):
        try:
            with open(self.DEFAULT_FILE, "w", encoding="utf-8") as f:
                json.dump(self.records, f, indent=2, ensure_ascii=False)
        except Exception:
            pass  # silently ignore save errors

    def _setup_ui(self):
        # Input frame
        input_frame = ttk.LabelFrame(self.root, text="New Record", padding=10)
        input_frame.pack(padx=10, pady=5, fill="x")

        ttk.Label(input_frame, text="Date (dd-mm-yy):").grid(row=0, column=0, sticky="w")
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Temperature:").grid(row=1, column=0, sticky="w")
        self.temp_entry = ttk.Entry(input_frame, width=15)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Description:").grid(row=2, column=0, sticky="w")
        self.desc_entry = ttk.Entry(input_frame, width=30)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=2, sticky="w")

        self.precip_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(input_frame, text="Precipitation", variable=self.precip_var).grid(
            row=3, column=1, sticky="w", pady=2
        )

        ttk.Button(input_frame, text="Add Record", command=self.add_record).grid(
            row=4, column=1, sticky="e", pady=5
        )

        # Table
        table_frame = ttk.Frame(self.root)
        table_frame.pack(padx=10, pady=5, fill="both", expand=True)

        columns = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("date", text="Date")
        self.tree.heading("temperature", text="Temperature")
        self.tree.heading("description", text="Description")
        self.tree.heading("precipitation", text="Precipitation")
        self.tree.column("date", width=100)
        self.tree.column("temperature", width=100)
        self.tree.column("description", width=200)
        self.tree.column("precipitation", width=100)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Fill table with loaded records
        for rec in self.records:
            self._insert_record(rec)

        # Filter frame
        filter_frame = ttk.LabelFrame(self.root, text="Filters", padding=10)
        filter_frame.pack(padx=10, pady=5, fill="x")

        ttk.Label(filter_frame, text="Date:").grid(row=0, column=0, sticky="w")
        self.filter_date_entry = ttk.Entry(filter_frame, width=15)
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(filter_frame, text="Temp >:").grid(row=0, column=2, sticky="w")
        self.filter_temp_entry = ttk.Entry(filter_frame, width=15)
        self.filter_temp_entry.grid(row=0, column=3, padx=5, pady=2, sticky="w")

        ttk.Button(filter_frame, text="Apply Filter", command=self.apply_filter).grid(
            row=0, column=4, padx=10
        )
        ttk.Button(filter_frame, text="Show All", command=self.show_all).grid(
            row=0, column=5, padx=5
        )

    def _validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%d-%m-%y")
            return True
        except ValueError:
            return False

    def _validate_temperature(self, temp_str):
        try:
            float(temp_str)
            return True
        except ValueError:
            return False

    def _validate_description(self, desc_str):
        return bool(desc_str.strip())

    def add_record(self):
        date = self.date_entry.get().strip()
        temp = self.temp_entry.get().strip()
        desc = self.desc_entry.get().strip()
        precip = self.precip_var.get()

        if not self._validate_date(date):
            messagebox.showerror("Error", "Date must be in dd-mm-yy format.")
            return
        if not self._validate_temperature(temp):
            messagebox.showerror("Error", "Temperature must be a number.")
            return
        if not self._validate_description(desc):
            messagebox.showerror("Error", "Description cannot be empty.")
            return

        record = {
            "date": date,
            "temperature": float(temp),
            "description": desc,
            "precipitation": precip
        }
        self.records.append(record)
        self._insert_record(record)
        self._clear_inputs()
        self._clear_filters()
        self.show_all()
        self._autosave()

    def _insert_record(self, record):
        self.tree.insert("", "end", values=(
            record["date"],
            record["temperature"],
            record["description"],
            "Yes" if record["precipitation"] else "No"
        ))

    def _clear_inputs(self):
        self.date_entry.delete(0, "end")
        self.temp_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.precip_var.set(False)

    def _clear_filters(self):
        self.filter_date_entry.delete(0, "end")
        self.filter_temp_entry.delete(0, "end")

    def show_all(self):
        self.tree.delete(*self.tree.get_children())
        for record in self.records:
            self._insert_record(record)

    def apply_filter(self):
        filter_date = self.filter_date_entry.get().strip()
        filter_temp = self.filter_temp_entry.get().strip()

        if filter_date and not self._validate_date(filter_date):
            messagebox.showerror("Error", "Filter date must be in dd-mm-yy format.")
            return
        if filter_temp and not self._validate_temperature(filter_temp):
            messagebox.showerror("Error", "Filter temperature must be a number.")
            return

        temp_threshold = float(filter_temp) if filter_temp else None

        filtered = []
        for rec in self.records:
            match = True
            if filter_date:
                if rec["date"] != filter_date:
                    match = False
            if match and temp_threshold is not None:
                if rec["temperature"] <= temp_threshold:
                    match = False
            if match:
                filtered.append(rec)

        self.tree.delete(*self.tree.get_children())
        for rec in filtered:
            self._insert_record(rec)


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()