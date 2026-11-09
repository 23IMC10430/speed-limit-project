"""OperatorDashboard (Tkinter GUI) including the SignDisplay.

The operator can
- enter the sensor values of one hour (or load an hour from the January data),
- enter air-quality values manually or fetch them live from the API,
- run one decision cycle and follow every step,
- approve or reject LLM reductions (human-in-the-loop),
- override the limit and see the decision log.
"""
import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd

from src import config
from src.decision_log_keeper import DecisionLogKeeper
from src.production_controller import ProductionController

SENSOR_FIELDS = [("light", "Light (lux)"), ("water", "Water on the road (µm)"),
                 ("temperature", "Temperature (°C)"), ("traffic", "Traffic (cars/second)"),
                 ("windStrength", "Wind strength (km/h)")]
AIR_FIELDS = [("pm10", "PM10 (µg/m³)"), ("pm2_5", "PM2.5 (µg/m³)"), ("no2", "NO2 (µg/m³)")]
EXAMPLE_HOUR = {"light": 0.1, "water": 0, "temperature": 3, "traffic": 10, "windStrength": 20}
EXAMPLE_AIR = {"pm10": 95, "pm2_5": 40, "no2": 120}


class SignDisplay:
    """SignDisplay: shows the speed limit like an overhead sign (red ring, black number)."""

    def __init__(self, parent):
        self.canvas = tk.Canvas(parent, width=220, height=220, bg="#1f2933", highlightthickness=0)
        self.canvas.pack(pady=10)
        self.current = None
        self._draw("–")

    def show(self, value):
        self.current = value
        self._draw(str(value))

    def _draw(self, text):
        self.canvas.delete("all")
        self.canvas.create_oval(15, 15, 205, 205, fill="white", outline="#d62828", width=22)
        self.canvas.create_text(110, 110, text=text, font=("Helvetica", 64, "bold"), fill="black")


class OperatorDashboard:
    def __init__(self, model, training_table=None):
        self.root = tk.Tk()
        self.root.title("SpeedLimit – Operator Dashboard")
        self.model = model
        self.training_table = training_table
        self.log = DecisionLogKeeper()
        self._build_layout()
        self.controller = ProductionController(model, self.sign, self.log)
        self._refresh_log()

    # --- Layout ------------------------------------------------------------------

    def _build_layout(self):
        self.root.columnconfigure(1, weight=1)
        left = ttk.Frame(self.root, padding=10)
        left.grid(row=0, column=0, sticky="ns")
        middle = ttk.Frame(self.root, padding=10)
        middle.grid(row=0, column=1, sticky="nsew")
        right = ttk.Frame(self.root, padding=10)
        right.grid(row=0, column=2, sticky="ns")

        # 1. Sensor input
        box = ttk.LabelFrame(left, text="1. Sensor values (one hour)", padding=8)
        box.pack(fill="x")
        self.sensor_entries = self._entry_rows(box, SENSOR_FIELDS, EXAMPLE_HOUR)
        load = ttk.Frame(box)
        load.pack(fill="x", pady=(6, 0))
        ttk.Label(load, text="Load January hour – day").pack(side="left")
        self.day = tk.Spinbox(load, from_=1, to=31, width=3)
        self.day.pack(side="left")
        ttk.Label(load, text="hour").pack(side="left")
        self.hour = tk.Spinbox(load, from_=0, to=23, width=3)
        self.hour.pack(side="left")
        ttk.Button(load, text="Load", command=self._load_hour).pack(side="left", padx=4)

        # 2. Air quality
        box = ttk.LabelFrame(left, text="2. Air quality", padding=8)
        box.pack(fill="x", pady=8)
        self.air_mode = tk.StringVar(value="manual")
        ttk.Radiobutton(box, text="Manual values", variable=self.air_mode, value="manual").pack(anchor="w")
        ttk.Radiobutton(box, text=f"Live API (Open-Meteo, {config.AIR_QUALITY_LOCATION['name']})",
                        variable=self.air_mode, value="live").pack(anchor="w")
        self.air_entries = self._entry_rows(box, AIR_FIELDS, EXAMPLE_AIR)

        ttk.Button(left, text="▶  Run decision (one hour)", command=self._run).pack(fill="x", pady=4)

        evaluation = self.model.evaluation
        year = "N+1" if "NPlus1" in str(evaluation.get("training_data")) else "N"
        info = (f"Model {self.model.version} (trained on year {year})\n"
                f"test MSE {evaluation.get('test_mse', 0):.2f} vs. baseline {evaluation.get('baseline_test_mse', 0):.2f}\n"
                f"LLM {config.LLM_MODEL}, prompt {config.PROMPT_VERSION}")
        ttk.Label(left, text=info, foreground="#555").pack(anchor="w", pady=6)

        # 3. Decision trace
        box = ttk.LabelFrame(middle, text="3. Decision trace", padding=8)
        box.pack(fill="both", expand=True)
        self.trace_text = tk.Text(box, width=70, height=22, wrap="word", font=("Menlo", 11))
        self.trace_text.pack(fill="both", expand=True)

        # 4. Decision log
        box = ttk.LabelFrame(middle, text="4. Decision log (latest first)", padding=8)
        box.pack(fill="both", expand=True, pady=(8, 0))
        self.log_list = tk.Listbox(box, height=8, font=("Menlo", 10))
        self.log_list.pack(fill="both", expand=True)
        self.log_status = ttk.Label(box, text="")
        self.log_status.pack(anchor="w")

        # 5. Sign and override
        box = ttk.LabelFrame(right, text="Overhead sign", padding=8)
        box.pack()
        self.sign = SignDisplay(box)
        self.status = ttk.Label(box, text="", wraplength=220, foreground="#d62828")
        self.status.pack()

        box = ttk.LabelFrame(right, text="Operator override", padding=8)
        box.pack(fill="x", pady=8)
        self.override_value = ttk.Combobox(box, values=config.ALLOWED_LIMITS, width=6)
        self.override_value.set(config.FALLBACK_LIMIT)
        self.override_value.pack(side="left")
        ttk.Button(box, text="Apply", command=self._override).pack(side="left", padx=4)
        ttk.Button(box, text="Clear", command=self._clear_override).pack(side="left")

    def _entry_rows(self, parent, fields, defaults):
        entries = {}
        for key, label in fields:
            row = ttk.Frame(parent)
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=label, width=22).pack(side="left")
            entry = ttk.Entry(row, width=10)
            entry.insert(0, str(defaults[key]))
            entry.pack(side="left")
            entries[key] = entry
        return entries

    # --- Actions -----------------------------------------------------------------

    def _load_hour(self):
        if self.training_table is None:
            messagebox.showinfo("No data", "The January table is not available.")
            return
        day, hour = int(self.day.get()), int(self.hour.get())
        match = self.training_table[(self.training_table["Day"] == day) & (self.training_table["Hour"] == hour)]
        if match.empty:
            messagebox.showinfo("No data", f"No data for day {day}, hour {hour}.")
            return
        row = match.iloc[0]
        for key, entry in self.sensor_entries.items():
            entry.delete(0, "end")
            entry.insert(0, f"{row[key]:.2f}")

    def _run(self):
        sensor_values = {key: entry.get().strip() or None for key, entry in self.sensor_entries.items()}
        air = None
        if self.air_mode.get() == "manual":
            try:
                air = {key: float(entry.get()) for key, entry in self.air_entries.items()}
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter numbers for the air-quality values.")
                return
        trace = self.controller.run_cycle(sensor_values, air_quality=air, approve=self._ask_approval)
        self._show_trace(trace)
        self._refresh_log()

    def _ask_approval(self, proposal):
        values = proposal["air_quality"]
        answer = messagebox.askyesnocancel(
            "Approve LLM reduction?",
            f"The LLM proposes {proposal['limit']} km/h because of the air quality\n"
            f"(PM10 {values['pm10']:.0f}, PM2.5 {values['pm2_5']:.0f}, NO2 {values['no2']:.0f} µg/m³).\n\n"
            "Yes = approve   No = reject   Cancel = no answer (more cautious value applies)")
        return answer  # True / False / None

    def _override(self):
        try:
            value = int(self.override_value.get())
        except ValueError:
            value = self.override_value.get()
        if self.controller.apply_override(value):
            self.status.config(text=f"Operator override active: {value} km/h")
        else:
            messagebox.showerror("Rejected", f"{value!r} is not an allowed limit (guardrail).")
        self._refresh_log()

    def _clear_override(self):
        self.controller.clear_override()
        self.status.config(text="Override cleared – automatic decisions resume.")
        self._refresh_log()

    # --- Display -------------------------------------------------------------------

    def _show_trace(self, trace):
        lines = []
        weather = trace.get("weather")
        if weather and weather["predictions"]:
            lines.append("Model predictions (near-accidents per hour):")
            for limit, value in weather["predictions"].items():
                marker = "  <= 1 ✔" if value <= config.MAX_NEAR_ACCIDENTS_PER_HOUR else ""
                lines.append(f"   {limit} km/h → {value:.3f}{marker}")
            lines.append("")
        lines.append("Steps:")
        lines += [f" {i}. {step}" for i, step in enumerate(trace["steps"], start=1)]
        lines.append("")
        lines.append(f"FINAL SPEED LIMIT: {trace.get('final_limit')} km/h")
        self.trace_text.delete("1.0", "end")
        self.trace_text.insert("1.0", "\n".join(lines))
        self.status.config(text=trace.get("alert") or trace.get("warning") or "")

    def _refresh_log(self):
        self.log_list.delete(0, "end")
        for entry in self.log.read_recent(10):
            details = entry.get("reason") or entry.get("approval") or entry.get("operator") or ""
            self.log_list.insert("end", f"{entry['timestamp']}  {entry['type']:<16} {entry.get('limit', '')!s:>3}  {details}")
        self.log_status.config(text="Log integrity (hash chain): " + ("intact ✔" if self.log.is_intact() else "CHANGED ✘"))

    def run(self):
        self.root.mainloop()


def start(model):
    table_file = config.PROCESSED_DIR / f"training_table_{config.TRAINING_READINGS_FILE.stem}.csv"
    table = pd.read_csv(table_file) if table_file.exists() else None
    OperatorDashboard(model, table).run()
