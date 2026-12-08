#!/usr/bin/env python3
"""Tkinter laboratory for trajectory-only DNA and explicit hysteretic state."""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import queue
import threading
import time as time_module
from typing import Any

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .baselines import RidgeNARX
from .certification import evaluate_forecast
from .continuous_dna_model import (
    ContinuousDNAModelConfig,
    ContinuousTrajectoryDNAModel,
    extract_cycle_geometries,
    extract_loop_records,
)
from .explicit_state import model_state_payload, trajectory_state_payload
from .hysteretic_world import WorldProgram, parameters_for_variant, simulate_world
from .io_utils import normalized_nrmse, write_json

APP_TITLE = "Relational Hysteretic Law Decoder — Trajectory DNA + Explicit State v0.9B"


@dataclass
class Session:
    time: np.ndarray
    input_signal: np.ndarray
    output_signal: np.ndarray
    source_name: str
    records: tuple[Any, ...]
    geometries: tuple[Any, ...]
    training_loop_count: int
    model: ContinuousTrajectoryDNAModel
    narx: RidgeNARX
    checkpoint_loop: int
    checkpoint_sample: int
    forecasts: dict[str, Any]
    metrics: dict[str, Any]


class FigurePanel(ttk.Frame):
    def __init__(self, parent: tk.Misc, *, figsize: tuple[float, float] = (10.0, 7.0)) -> None:
        super().__init__(parent)
        self.figure = Figure(figsize=figsize, dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.toolbar = NavigationToolbar2Tk(self.canvas, self, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.pack(fill=tk.X)


class HystereticLabGUI:
    def __init__(self, root: tk.Tk, *, demo: bool = False) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1580x980")
        self.root.minsize(1180, 760)
        self.demo = demo
        self.queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.session: Session | None = None
        self.loaded_csv: tuple[np.ndarray, np.ndarray, np.ndarray, str] | None = None
        self._build_style()
        self._build_variables()
        self._build_ui()
        self._poll_queue()
        if demo:
            self.root.after(250, self.start_training)

    def _build_style(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Title.TLabel", font=("TkDefaultFont", 12, "bold"))
        style.configure("Metric.TLabel", font=("TkDefaultFont", 10, "bold"))

    def _build_variables(self) -> None:
        self.source_var = tk.StringVar(value="Syntetyczny Bouc–Wen")
        self.variant_var = tk.StringVar(value="1")
        self.duration_var = tk.StringVar(value="130")
        self.dt_var = tk.StringVar(value="0.01")
        self.training_fraction_var = tk.StringVar(value="0.58")
        self.horizon_var = tk.StringVar(value="3.0")
        self.harmonics_var = tk.StringVar(value="8")
        self.history_var = tk.StringVar(value="3")
        self.memory_rank_var = tk.StringVar(value="8")
        self.checkpoint_var = tk.IntVar(value=0)
        self.status_var = tk.StringVar(value="Gotowy. Wygeneruj benchmark albo wczytaj CSV.")
        self.progress_var = tk.DoubleVar(value=0.0)
        self.metric_vars = {
            name: tk.StringVar(value="—")
            for name in (
                "NRMSE 0.5 s",
                "NRMSE 1 s",
                "NRMSE 2 s",
                "NRMSE 3 s",
                "Trajektorie",
                "Energia pętli",
                "Zgodność portów",
                "DNA edit",
            )
        }

    def _build_ui(self) -> None:
        top = ttk.Frame(self.root, padding=(8, 6))
        top.pack(fill=tk.X)
        ttk.Label(top, text=APP_TITLE, style="Title.TLabel").pack(side=tk.LEFT, padx=(0, 16))
        ttk.Button(top, text="UCZ / KOMPILUJ", command=self.start_training).pack(side=tk.LEFT, padx=3)
        ttk.Button(top, text="Wczytaj CSV", command=self.load_csv).pack(side=tk.LEFT, padx=3)
        ttk.Button(top, text="Eksport predykcji", command=self.export_prediction).pack(side=tk.LEFT, padx=3)
        ttk.Button(top, text="Eksport trajektorii i stanu", command=self.export_current_dna).pack(side=tk.LEFT, padx=3)

        pane = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 6))
        left = ttk.Frame(pane, width=390)
        right = ttk.Frame(pane)
        pane.add(left, weight=0)
        pane.add(right, weight=1)

        controls = ttk.Notebook(left)
        controls.pack(fill=tk.BOTH, expand=True)
        self._build_data_controls(controls)
        self._build_model_controls(controls)
        self._build_metrics_controls(controls)
        self._build_report_controls(controls)

        plots = ttk.Notebook(right)
        plots.pack(fill=tk.BOTH, expand=True)
        self.signal_panel = FigurePanel(plots)
        self.loop_panel = FigurePanel(plots)
        self.dna_panel = FigurePanel(plots)
        self.state_panel = FigurePanel(plots)
        self.history_panel = FigurePanel(plots)
        plots.add(self.signal_panel, text="Predykcja 3 s")
        plots.add(self.loop_panel, text="Pętle / energia")
        plots.add(self.dna_panel, text="DNA trajektorii / porty")
        plots.add(self.state_panel, text="Stan jawny")
        plots.add(self.history_panel, text="Historia / ablacje")

        bottom = ttk.Frame(self.root, padding=(8, 2))
        bottom.pack(fill=tk.X)
        ttk.Label(bottom, textvariable=self.status_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Progressbar(bottom, variable=self.progress_var, maximum=1.0, length=260).pack(side=tk.RIGHT)

    def _build_data_controls(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=10)
        notebook.add(tab, text="Dane")
        rows = [
            ("Źródło", self.source_var),
            ("Wariant świata", self.variant_var),
            ("Czas [s]", self.duration_var),
            ("dt [s]", self.dt_var),
            ("Część treningowa", self.training_fraction_var),
        ]
        for row, (label, variable) in enumerate(rows):
            ttk.Label(tab, text=label).grid(row=row, column=0, sticky="w", pady=3)
            if row == 0:
                ttk.Combobox(tab, textvariable=variable, values=("Syntetyczny Bouc–Wen", "CSV"), state="readonly").grid(row=row, column=1, sticky="ew")
            else:
                ttk.Entry(tab, textvariable=variable).grid(row=row, column=1, sticky="ew")
        ttk.Label(tab, text="CSV: kolumny time,input,output", wraplength=320).grid(row=len(rows), column=0, columnspan=2, sticky="w", pady=8)
        tab.columnconfigure(1, weight=1)

    def _build_model_controls(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=10)
        notebook.add(tab, text="Model")
        rows = [
            ("Horyzont [s]", self.horizon_var),
            ("Harmoniczne pętli", self.harmonics_var),
            ("Historia [pętle]", self.history_var),
            ("Ranga pamięci", self.memory_rank_var),
        ]
        for row, (label, variable) in enumerate(rows):
            ttk.Label(tab, text=label).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Entry(tab, textvariable=variable).grid(row=row, column=1, sticky="ew")
        ttk.Separator(tab).grid(row=len(rows), column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(tab, text="Próbka / trajektoria testowa").grid(row=len(rows)+1, column=0, columnspan=2, sticky="w")
        self.checkpoint_scale = ttk.Scale(tab, from_=0, to=1, variable=self.checkpoint_var, command=self._checkpoint_changed)
        self.checkpoint_scale.grid(row=len(rows)+2, column=0, columnspan=2, sticky="ew", pady=6)
        self.checkpoint_label = ttk.Label(tab, text="—")
        self.checkpoint_label.grid(row=len(rows)+3, column=0, columnspan=2, sticky="w")
        ttk.Button(tab, text="Przelicz tę próbkę", command=self.recompute_checkpoint).grid(row=len(rows)+4, column=0, columnspan=2, sticky="ew", pady=6)
        ttk.Label(
            tab,
            text="Każda pętla rekompiluje tylko trasę A/C/G/T. Współczynniki, porty, pamięć i macierze modelu pozostają jawnym stanem liczbowym.",
            wraplength=330,
        ).grid(row=len(rows)+5, column=0, columnspan=2, sticky="w", pady=8)
        tab.columnconfigure(1, weight=1)

    def _build_metrics_controls(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=10)
        notebook.add(tab, text="Certyfikat")
        for row, (name, variable) in enumerate(self.metric_vars.items()):
            ttk.Label(tab, text=name).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Label(tab, textvariable=variable, style="Metric.TLabel").grid(row=row, column=1, sticky="e", pady=3)
        ttk.Separator(tab).grid(row=len(self.metric_vars), column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(
            tab,
            text="Certyfikat łączy błąd sygnału, energię pętli, 12-portowy imprint i ablacją historii. Mały NRMSE sam nie wystarcza.",
            wraplength=330,
        ).grid(row=len(self.metric_vars)+1, column=0, columnspan=2, sticky="w")
        tab.columnconfigure(1, weight=1)

    def _build_report_controls(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=6)
        notebook.add(tab, text="Raport")
        self.report = tk.Text(tab, wrap="word", font=("TkFixedFont", 9))
        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.report.yview)
        self.report.configure(yscrollcommand=scroll.set)
        self.report.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def load_csv(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Wszystkie", "*.*")])
        if not path:
            return
        try:
            data = np.genfromtxt(path, delimiter=",", names=True, dtype=float)
            names = {name.lower(): name for name in data.dtype.names or ()}
            time_name = names.get("time") or names.get("t")
            input_name = names.get("input") or names.get("u") or names.get("displacement")
            output_name = names.get("output") or names.get("y") or names.get("force")
            if not (time_name and input_name and output_name):
                raise ValueError("brak kolumn time,input,output")
            self.loaded_csv = (
                np.asarray(data[time_name], dtype=float),
                np.asarray(data[input_name], dtype=float),
                np.asarray(data[output_name], dtype=float),
                Path(path).name,
            )
            self.source_var.set("CSV")
            self.status_var.set(f"Wczytano {Path(path).name}. Kliknij UCZ / KOMPILUJ.")
        except Exception as error:
            messagebox.showerror("Błąd CSV", str(error))

    def _load_data(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, str]:
        if self.source_var.get() == "CSV":
            if self.loaded_csv is None:
                raise ValueError("najpierw wczytaj CSV")
            return self.loaded_csv
        duration = float(self.duration_var.get())
        dt = float(self.dt_var.get())
        variant = int(self.variant_var.get())
        world = simulate_world(
            WorldProgram(duration=duration, dt=dt, seed=1300 + variant, variant=variant),
            parameters_for_variant(variant),
        )
        return world.time, world.input_displacement, world.output_force, f"Bouc-Wen variant {variant}"

    def start_training(self) -> None:
        if self.progress_var.get() > 0.0 and self.progress_var.get() < 1.0:
            return
        self.progress_var.set(0.03)
        self.status_var.set("Analizuję pełne trajektorie i kompiluję ich DNA…")
        thread = threading.Thread(target=self._training_worker, daemon=True)
        thread.start()

    def _training_worker(self) -> None:
        try:
            time, input_signal, output_signal, source_name = self._load_data()
            self.queue.put(("progress", 0.18, "Wykrywam zamknięte trajektorie…"))
            config = ContinuousDNAModelConfig(
                harmonic_count=int(self.harmonics_var.get()),
                history_depth=int(self.history_var.get()),
                memory_rank=int(self.memory_rank_var.get()),
            )
            records, _ = extract_loop_records(time, input_signal, output_signal, config)
            geometries, _ = extract_cycle_geometries(time, input_signal)
            fraction = float(self.training_fraction_var.get())
            training_loop_count = max(config.minimum_training_loops, int(len(records) * fraction))
            training_loop_count = min(training_loop_count, len(records) - 5)
            self.queue.put(("progress", 0.42, "Uczę operator jawnego stanu pętli…"))
            model = ContinuousTrajectoryDNAModel(config)
            fit_summary = model.fit(records, training_loop_count)
            narx = RidgeNARX()
            train_stop = records[training_loop_count - 1].stop
            narx.fit(input_signal[:train_stop], output_signal[:train_stop])
            checkpoint_loop = min(training_loop_count + 3, len(records) - 4)
            session = self._compute_session(
                time,
                input_signal,
                output_signal,
                source_name,
                records,
                geometries,
                training_loop_count,
                model,
                narx,
                checkpoint_loop,
            )
            self.queue.put(("session", session, fit_summary))
        except Exception as error:
            self.queue.put(("error", str(error)))

    def _compute_session(
        self,
        time: np.ndarray,
        input_signal: np.ndarray,
        output_signal: np.ndarray,
        source_name: str,
        records: tuple[Any, ...],
        geometries: tuple[Any, ...],
        training_loop_count: int,
        model: ContinuousTrajectoryDNAModel,
        narx: RidgeNARX,
        checkpoint_loop: int,
    ) -> Session:
        geometry = geometries[checkpoint_loop]
        checkpoint_sample = geometry.start + int(0.35 * (geometry.stop - geometry.start))
        observed = output_signal.copy()
        observed[checkpoint_sample + 1 :] = np.nan
        context = records[training_loop_count:checkpoint_loop]
        forecasts: dict[str, Any] = {}
        for mode in ("full", "frozen_state", "shuffled_history", "no_trajectory_dna", "no_history"):
            forecasts[mode] = model.forecast(
                time=time,
                input_signal=input_signal,
                observed_output=observed,
                cycle_geometries=geometries,
                completed_context=context,
                sample_index=checkpoint_sample,
                horizon_seconds=float(self.horizon_var.get()),
                mode=mode,
                shuffled_seed=19,
            )
        full = forecasts["full"]
        narx_prediction, narx_uncertainty = narx.forecast(
            input_signal=input_signal,
            observed_output=observed,
            sample_index=checkpoint_sample,
            sample_count=len(full.prediction),
        )
        forecasts["ridge_narx"] = (narx_prediction, narx_uncertainty)
        metrics = evaluate_forecast(
            full,
            time=time,
            input_signal=input_signal,
            true_output=output_signal,
            geometries=geometries,
        )
        metrics["baseline_nrmse"] = {
            mode: normalized_nrmse(output_signal[value.sample_indices], value.prediction)
            for mode, value in forecasts.items()
            if mode not in ("ridge_narx",)
        }
        metrics["baseline_nrmse"]["ridge_narx"] = normalized_nrmse(
            output_signal[full.sample_indices[: len(narx_prediction)]], narx_prediction
        )
        return Session(
            time=time,
            input_signal=input_signal,
            output_signal=output_signal,
            source_name=source_name,
            records=records,
            geometries=geometries,
            training_loop_count=training_loop_count,
            model=model,
            narx=narx,
            checkpoint_loop=checkpoint_loop,
            checkpoint_sample=checkpoint_sample,
            forecasts=forecasts,
            metrics=metrics,
        )

    def _poll_queue(self) -> None:
        try:
            while True:
                message = self.queue.get_nowait()
                kind = message[0]
                if kind == "progress":
                    self.progress_var.set(float(message[1]))
                    self.status_var.set(str(message[2]))
                elif kind == "session":
                    self.session = message[1]
                    fit_summary = message[2]
                    self.progress_var.set(1.0)
                    self.status_var.set("Model gotowy. Wybierz próbkę i eksperymentuj.")
                    self._configure_checkpoint_slider()
                    self._render_all(fit_summary)
                elif kind == "error":
                    self.progress_var.set(0.0)
                    self.status_var.set("Błąd")
                    messagebox.showerror("Błąd", message[1])
        except queue.Empty:
            pass
        self.root.after(100, self._poll_queue)

    def _configure_checkpoint_slider(self) -> None:
        assert self.session is not None
        low = self.session.training_loop_count + 2
        high = len(self.session.records) - 4
        self.checkpoint_scale.configure(from_=low, to=high)
        self.checkpoint_var.set(self.session.checkpoint_loop)
        self._update_checkpoint_label()

    def _checkpoint_changed(self, _value: str | None = None) -> None:
        self._update_checkpoint_label()

    def _update_checkpoint_label(self) -> None:
        if self.session is None:
            return
        index = int(round(self.checkpoint_var.get()))
        index = max(0, min(index, len(self.session.geometries) - 1))
        geometry = self.session.geometries[index]
        sample = geometry.start + int(0.35 * (geometry.stop - geometry.start))
        self.checkpoint_label.configure(text=f"pętla {index}, t = {self.session.time[sample]:.3f} s")

    def recompute_checkpoint(self) -> None:
        if self.session is None:
            return
        try:
            index = int(round(self.checkpoint_var.get()))
            self.session = self._compute_session(
                self.session.time,
                self.session.input_signal,
                self.session.output_signal,
                self.session.source_name,
                self.session.records,
                self.session.geometries,
                self.session.training_loop_count,
                self.session.model,
                self.session.narx,
                index,
            )
            self._render_all(None)
            self.status_var.set("Przeliczono wybraną próbkę.")
        except Exception as error:
            messagebox.showerror("Błąd predykcji", str(error))

    def _render_all(self, fit_summary: Any) -> None:
        self._render_signal()
        self._render_loops()
        self._render_dna()
        self._render_state()
        self._render_history()
        self._render_metrics()
        self._render_report(fit_summary)
        self.root.update_idletasks()

    def _render_signal(self) -> None:
        assert self.session is not None
        session = self.session
        forecast = session.forecasts["full"]
        figure = self.signal_panel.figure
        figure.clear()
        ax1 = figure.add_subplot(211)
        ax2 = figure.add_subplot(212, sharex=ax1)
        dt = float(np.median(np.diff(session.time)))
        start = max(0, session.checkpoint_sample - int(round(5.0 / dt)))
        stop = int(forecast.sample_indices[-1]) + 1
        ax1.plot(session.time[start:stop], session.output_signal[start:stop], label="pomiar", linewidth=1.2)
        ax1.plot(session.time[forecast.sample_indices], forecast.prediction, label="trajektoria + stan", linewidth=1.8)
        narx = session.forecasts["ridge_narx"][0]
        ax1.plot(session.time[forecast.sample_indices[:len(narx)]], narx, label="ridge NARX", alpha=0.8)
        ax1.fill_between(
            session.time[forecast.sample_indices],
            forecast.prediction - 2.0 * forecast.uncertainty_1sigma,
            forecast.prediction + 2.0 * forecast.uncertainty_1sigma,
            alpha=0.18,
            label="±2σ",
        )
        ax1.axvline(session.time[session.checkpoint_sample], linestyle="--", linewidth=1.0)
        ax1.set_ylabel("siła y")
        ax1.legend(loc="upper right", ncol=2)
        ax1.grid(True, alpha=0.25)
        ax2.plot(session.time[start:stop], session.input_signal[start:stop])
        ax2.axvline(session.time[session.checkpoint_sample], linestyle="--", linewidth=1.0)
        for loop in forecast.prediction_loops:
            ax2.axvspan(session.time[loop.start], session.time[min(loop.stop-1, len(session.time)-1)], alpha=0.08)
        ax2.set_xlabel("czas [s]")
        ax2.set_ylabel("wejście u")
        ax2.grid(True, alpha=0.25)
        figure.suptitle(f"{session.source_name}: {forecast.trajectory_count} trajektorie w horyzoncie {forecast.horizon_seconds:.2f} s")
        figure.tight_layout()
        self.signal_panel.canvas.draw_idle()

    def _render_loops(self) -> None:
        assert self.session is not None
        session = self.session
        forecast = session.forecasts["full"]
        figure = self.loop_panel.figure
        figure.clear()
        ax1 = figure.add_subplot(121)
        ax2 = figure.add_subplot(122)
        indices = forecast.sample_indices
        ax1.plot(session.input_signal[indices], session.output_signal[indices], label="prawda")
        ax1.plot(session.input_signal[indices], forecast.prediction, label="predykcja")
        ax1.scatter(
            [session.input_signal[session.checkpoint_sample]],
            [session.output_signal[session.checkpoint_sample]],
            s=35,
            label="próbka",
        )
        ax1.set_xlabel("u")
        ax1.set_ylabel("y")
        ax1.set_title("Trajektoria w przestrzeni histerezy")
        ax1.grid(True, alpha=0.25)
        ax1.legend()
        areas_true: list[float] = []
        areas_pred: list[float] = []
        labels: list[str] = []
        for loop in forecast.prediction_loops:
            if loop.start < session.checkpoint_sample or loop.stop - 1 > indices[-1]:
                continue
            labels.append(str(loop.loop_index))
            areas_pred.append(float(loop.output_descriptor[0]))
            areas_true.append(float(np.trapezoid(session.output_signal[loop.start:loop.stop], session.input_signal[loop.start:loop.stop])))
        x = np.arange(len(labels))
        ax2.bar(x - 0.18, areas_true, width=0.36, label="prawda")
        ax2.bar(x + 0.18, areas_pred, width=0.36, label="predykcja")
        ax2.set_xticks(x, labels)
        ax2.set_xlabel("pełna przyszła pętla")
        ax2.set_ylabel("∮ y du")
        ax2.set_title("Energia / pole pętli")
        ax2.grid(True, axis="y", alpha=0.25)
        ax2.legend()
        figure.tight_layout()
        self.loop_panel.canvas.draw_idle()

    def _render_dna(self) -> None:
        assert self.session is not None
        forecast = self.session.forecasts["full"]
        current = forecast.prediction_loops[0]
        figure = self.dna_panel.figure
        figure.clear()
        ax1 = figure.add_subplot(221)
        ax2 = figure.add_subplot(222)
        ax3 = figure.add_subplot(212)
        matrix = np.zeros((4, 4), dtype=float)
        ports = iter(current.port_vector)
        for row in range(4):
            for column in range(4):
                if row != column:
                    matrix[row, column] = next(ports)
        image = ax1.imshow(matrix)
        ax1.set_title("12 miękkich portów")
        ax1.set_xlabel("wyjście")
        ax1.set_ylabel("wejście")
        figure.colorbar(image, ax=ax1, fraction=0.046)
        ax2.bar(np.arange(4), current.dwell_fractions)
        ax2.set_xticks(np.arange(4), list("ACGT"))
        ax2.set_ylim(0.0, 1.0)
        ax2.set_title("jawny czas przebywania na twarzach")
        ax2.set_xlabel("twarz")
        dna = current.short_dna
        values = np.asarray(["ACGT".index(base) for base in dna], dtype=int)
        width = 96
        height = int(np.ceil(len(values) / width))
        padded = np.full(width * height, np.nan)
        padded[:len(values)] = values
        ax3.imshow(padded.reshape(height, width), aspect="auto", interpolation="nearest")
        ax3.set_title(f"DNA tylko trasy: {len(dna)} baz / {current.transition_count} zmian twarzy")
        ax3.set_xlabel("pozycja")
        ax3.set_ylabel("wiersz")
        figure.tight_layout()
        self.dna_panel.canvas.draw_idle()

    def _render_state(self) -> None:
        assert self.session is not None
        current = self.session.forecasts["full"].prediction_loops[0]
        figure = self.state_panel.figure
        figure.clear()
        ax1 = figure.add_subplot(221)
        ax2 = figure.add_subplot(222)
        ax3 = figure.add_subplot(223)
        ax4 = figure.add_subplot(224)
        ax1.bar(np.arange(len(current.coefficients)), current.coefficients)
        ax1.set_title("jawne współczynniki pętli")
        ax1.set_xlabel("DC / cos / sin")
        ax2.bar(np.arange(len(current.input_descriptor)), current.input_descriptor)
        ax2.set_title("jawny opis wejścia")
        ax3.bar(np.arange(len(current.output_descriptor)), current.output_descriptor)
        ax3.set_title("jawny opis wyjścia")
        ax4.bar(np.arange(len(current.history_state)), current.history_state)
        ax4.set_title("jawna pamięć latentna")
        for axis in (ax1, ax2, ax3, ax4):
            axis.grid(True, axis="y", alpha=0.22)
        figure.suptitle("Żadna z tych liczb nie jest kodowana w A/C/G/T")
        figure.tight_layout()
        self.state_panel.canvas.draw_idle()

    def _render_history(self) -> None:
        assert self.session is not None
        session = self.session
        figure = self.history_panel.figure
        figure.clear()
        ax1 = figure.add_subplot(211)
        ax2 = figure.add_subplot(212)
        start = max(0, session.checkpoint_loop - 18)
        loops = session.records[start:session.checkpoint_loop]
        ax1.plot([loop.loop_index for loop in loops], [loop.output_descriptor[0] for loop in loops], marker="o", label="pole pętli")
        ax1.set_ylabel("∮ y du")
        ax1.set_title("Historia, z której aktualizuje się DNA")
        ax1.grid(True, alpha=0.25)
        modes = ["full", "frozen_state", "shuffled_history", "no_trajectory_dna", "no_history", "ridge_narx"]
        labels = ["trasa+stan", "zamrożony stan", "shuffle historii", "bez trasy DNA", "bez historii", "NARX"]
        values = [session.metrics["baseline_nrmse"][mode] for mode in modes]
        ax2.bar(np.arange(len(values)), values)
        ax2.set_xticks(np.arange(len(values)), labels, rotation=15, ha="right")
        ax2.set_ylabel("NRMSE 3 s")
        ax2.set_title("Ablacje przyczynowe")
        ax2.grid(True, axis="y", alpha=0.25)
        figure.tight_layout()
        self.history_panel.canvas.draw_idle()

    def _render_metrics(self) -> None:
        assert self.session is not None
        metrics = self.session.metrics
        mapping = {
            "NRMSE 0.5 s": metrics["nrmse_0.5s"],
            "NRMSE 1 s": metrics["nrmse_1.0s"],
            "NRMSE 2 s": metrics["nrmse_2.0s"],
            "NRMSE 3 s": metrics["nrmse_3s"],
            "Trajektorie": metrics["trajectory_count"],
            "Energia pętli": metrics["median_energy_relative_error"],
            "Zgodność portów": metrics["median_port_cosine"],
            "DNA edit": metrics["median_trajectory_dna_edit"],
        }
        for name, value in mapping.items():
            if isinstance(value, (int, np.integer)):
                text = str(value)
            elif np.isfinite(float(value)):
                text = f"{float(value):.6g}"
            else:
                text = "brak pełnej pętli"
            self.metric_vars[name].set(text)

    def _render_report(self, fit_summary: Any) -> None:
        assert self.session is not None
        session = self.session
        forecast = session.forecasts["full"]
        current = forecast.prediction_loops[0]
        lines = [
            APP_TITLE,
            "=" * len(APP_TITLE),
            "",
            f"Źródło: {session.source_name}",
            f"Próbek: {len(session.time)}",
            f"Pełnych trajektorii: {len(session.records)}",
            f"Trajektorii treningowych: {session.training_loop_count}",
            f"Próbka predykcji: {session.checkpoint_sample} / t={session.time[session.checkpoint_sample]:.4f}s",
            f"Trajektorie w horyzoncie: {forecast.trajectory_count}",
            "",
            "DNA TRAJEKTORII",
            f"DNA SHA prefix: {current.dna_sha256[:24]}",
            f"DNA bases: {len(current.short_dna)}",
            f"face transitions: {current.transition_count}",
            f"partial readback: {current.is_partial_readback}",
            "A/C/G/T nie zawiera współczynników, portów ani pamięci.",
            "",
            "METRYKI",
            json.dumps(session.metrics, ensure_ascii=False, indent=2, default=float),
            "",
            "KONTRAKT",
            "- future input is known as an environment port",
            "- future output is never used by the forecast",
            "- trajectory DNA is recompiled after every complete loop",
            "- all continuous state and learned matrices are explicit",
            "- partial current loop updates the explicit prior continuously",
            "- certification uses signal, loop energy, port imprint and causal ablations",
        ]
        if fit_summary is not None:
            lines.extend(["", "FIT", json.dumps(asdict(fit_summary), indent=2, ensure_ascii=False)])
        self.report.delete("1.0", tk.END)
        self.report.insert("1.0", "\n".join(lines))

    def export_prediction(self) -> None:
        if self.session is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        forecast = self.session.forecasts["full"]
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["time", "input", "true_output", "predicted_output", "sigma"])
            for index, prediction, sigma in zip(forecast.sample_indices, forecast.prediction, forecast.uncertainty_1sigma):
                writer.writerow([
                    self.session.time[index],
                    self.session.input_signal[index],
                    self.session.output_signal[index],
                    prediction,
                    sigma,
                ])
        self.status_var.set(f"Zapisano {Path(path).name}")

    def export_current_dna(self) -> None:
        if self.session is None:
            return
        directory = filedialog.askdirectory()
        if not directory:
            return
        loop = self.session.forecasts["full"].prediction_loops[0]
        destination = Path(directory)
        (destination / "CURRENT_TRAJECTORY.dna").write_text(loop.short_dna + "\n", encoding="ascii")
        write_json(destination / "CURRENT_TRAJECTORY_STATE.json", trajectory_state_payload(loop))
        write_json(destination / "CURRENT_MODEL_STATE.json", model_state_payload(self.session.model))
        self.status_var.set("Wyeksportowano trajektorię DNA i jawny stan.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    arguments = parser.parse_args()
    root = tk.Tk()
    HystereticLabGUI(root, demo=arguments.demo)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
