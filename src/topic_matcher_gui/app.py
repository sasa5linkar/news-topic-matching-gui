"""Tkinter desktop GUI for local topic ranking."""
from __future__ import annotations

import logging
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from topic_matcher_gui.inference import LocalTopicRanker, Prediction, get_models_dir


class TopicMatcherApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.ranker = LocalTopicRanker()
        self.model_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.root.title("News Topic Matcher")
        self.root.geometry("980x720")
        self.root.minsize(760, 560)

        self._build_ui()
        self._refresh_models(initial=True)
        self.root.bind("<Control-Return>", self._start_prediction_event)
        self.root.bind("<Control-KP_Enter>", self._start_prediction_event)
        self.root.after(0, self.input_text.focus_set)

    def _build_ui(self) -> None:
        main_frame = ttk.Frame(self.root, padding=16)
        main_frame.grid(row=0, column=0, sticky="nsew")

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(4, weight=3)
        main_frame.grid_rowconfigure(7, weight=2)
        main_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(
            main_frame,
            text="Choose a local model, paste article text, then run the topic ranking.",
        ).grid(row=0, column=0, sticky="w")

        model_frame = ttk.Frame(main_frame)
        model_frame.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        model_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(model_frame, text="Model").grid(row=0, column=0, sticky="w", padx=(0, 12))
        self.model_combo = ttk.Combobox(
            model_frame,
            textvariable=self.model_var,
            state="readonly",
            postcommand=self._refresh_models,
        )
        self.model_combo.grid(row=0, column=1, sticky="ew")
        self.model_combo.bind("<MouseWheel>", self._cycle_model_mousewheel)
        self.model_combo.bind("<Up>", self._select_previous_model)
        self.model_combo.bind("<Down>", self._select_next_model)

        ttk.Label(
            main_frame,
            text=f"Local models folder: {get_models_dir()}",
        ).grid(row=2, column=0, sticky="w", pady=(8, 8))

        ttk.Label(main_frame, text="Article text").grid(row=3, column=0, sticky="nw")
        self.input_text = tk.Text(
            main_frame,
            wrap="word",
            height=18,
            font=("Segoe UI", 11),
        )
        self.input_text.grid(row=4, column=0, sticky="nsew", pady=(6, 12))

        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        action_frame.grid_columnconfigure(3, weight=1)

        self.predict_button = ttk.Button(
            action_frame,
            text="Run Ranking",
            command=self._start_prediction,
        )
        self.predict_button.grid(row=0, column=0, sticky="w")

        self.clear_button = ttk.Button(
            action_frame,
            text="Clear Text",
            command=self._clear_text,
        )
        self.clear_button.grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.paste_button = ttk.Button(
            action_frame,
            text="Paste Clipboard",
            command=self._paste_clipboard,
        )
        self.paste_button.grid(row=0, column=2, sticky="w", padx=(8, 0))

        self.paste_run_button = ttk.Button(
            action_frame,
            text="Paste and Run",
            command=self._paste_and_run,
        )
        self.paste_run_button.grid(row=0, column=3, sticky="w", padx=(8, 0))

        self.refresh_button = ttk.Button(
            action_frame,
            text="Refresh Models",
            command=self._refresh_models,
        )
        self.refresh_button.grid(row=0, column=4, sticky="w", padx=(8, 0))

        ttk.Label(action_frame, text="Ctrl+Enter to run").grid(
            row=0,
            column=5,
            sticky="e",
            padx=(12, 12),
        )

        self.progress = ttk.Progressbar(action_frame, mode="indeterminate", length=180)
        self.progress.grid(row=0, column=6, sticky="e")

        ttk.Label(main_frame, text="Ranked topics").grid(row=6, column=0, sticky="w", pady=(8, 6))
        self.results = ttk.Treeview(
            main_frame,
            columns=("rank", "topic", "score"),
            show="headings",
            height=8,
        )
        self.results.heading("rank", text="#")
        self.results.heading("topic", text="Topic")
        self.results.heading("score", text="Similarity")
        self.results.column("rank", width=70, anchor="center", stretch=False)
        self.results.column("topic", width=560, anchor="w")
        self.results.column("score", width=140, anchor="center", stretch=False)
        self.results.grid(row=7, column=0, sticky="nsew")

        status = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            wraplength=920,
            justify="left",
        )
        status.grid(row=8, column=0, sticky="w", pady=(12, 0))

    def _refresh_models(self, initial: bool = False) -> None:
        available_models = self.ranker.available_models()
        names = [model.name for model in available_models]
        current_value = self.model_var.get()
        self.model_combo["values"] = names

        if names:
            if current_value not in names:
                self.model_var.set(names[0])
            if initial:
                self.status_var.set(
                    f"Ready. Found {len(names)} local model(s) in {get_models_dir()}."
                )
        else:
            self.model_var.set("")
            self.status_var.set(
                f"No local models found in {get_models_dir()}. Copy a trained model folder there first."
            )

    def _start_prediction_event(self, _event=None) -> str:
        self._start_prediction()
        return "break"

    def _cycle_model_mousewheel(self, event: tk.Event) -> str:
        if self.model_combo.cget("state") == "disabled":
            return "break"

        direction = -1 if event.delta > 0 else 1
        self._shift_model_selection(direction)
        return "break"

    def _select_previous_model(self, _event=None) -> str:
        self._shift_model_selection(-1)
        return "break"

    def _select_next_model(self, _event=None) -> str:
        self._shift_model_selection(1)
        return "break"

    def _shift_model_selection(self, direction: int) -> None:
        values = list(self.model_combo.cget("values"))
        if not values:
            return

        current_value = self.model_var.get()
        try:
            current_index = values.index(current_value)
        except ValueError:
            current_index = 0

        next_index = (current_index + direction) % len(values)
        self.model_var.set(values[next_index])

    def _start_prediction(self) -> None:
        if self.predict_button.instate(("disabled",)):
            return

        text = self.input_text.get("1.0", "end").strip()
        model_name = self.model_var.get().strip()

        if not model_name:
            messagebox.showwarning(
                title="No model available",
                message="Copy at least one trained model folder into models/ before running prediction.",
            )
            return

        if not text:
            messagebox.showwarning(
                title="Missing text",
                message="Paste article text into the input box first.",
            )
            return

        self._clear_results()
        self._set_busy_state(True)
        self.status_var.set(
            f"Running ranking with {model_name}... If the model is large, startup can take a few seconds."
        )

        worker = threading.Thread(
            target=self._run_prediction,
            args=(model_name, text),
            daemon=True,
        )
        worker.start()

    def _run_prediction(self, model_name: str, text: str) -> None:
        try:
            predictions = self.ranker.predict(model_name=model_name, text=text, top_k=5)
        except Exception as exc:
            self.root.after(0, lambda: self._handle_failure(str(exc)))
            return

        self.root.after(0, lambda: self._handle_success(model_name, predictions))

    def _handle_success(self, model_name: str, predictions: list[Prediction]) -> None:
        for prediction in predictions:
            self.results.insert(
                "",
                "end",
                values=(prediction.rank, prediction.topic, f"{prediction.score:.4f}"),
            )

        self._set_busy_state(False)
        self.status_var.set(f"Finished ranking topics with {model_name}.")

    def _handle_failure(self, error_message: str) -> None:
        self._set_busy_state(False)
        self.status_var.set(f"Prediction failed: {error_message}")
        messagebox.showerror(title="Prediction failed", message=error_message)

    def _set_busy_state(self, is_busy: bool) -> None:
        combo_state = "disabled" if is_busy else "readonly"
        button_state = "disabled" if is_busy else "normal"
        text_state = "disabled" if is_busy else "normal"

        self.predict_button.config(state=button_state)
        self.clear_button.config(state=button_state)
        self.paste_button.config(state=button_state)
        self.paste_run_button.config(state=button_state)
        self.refresh_button.config(state=button_state)
        self.model_combo.config(state=combo_state)
        self.input_text.config(state=text_state)

        if is_busy:
            self.progress.start(12)
        else:
            self.progress.stop()

    def _clear_text(self) -> None:
        self.input_text.delete("1.0", "end")
        self._clear_results()
        self.status_var.set("Ready for a new article.")
        self.input_text.focus_set()

    def _paste_clipboard(self) -> bool:
        try:
            clipboard_text = self.root.clipboard_get()
        except tk.TclError:
            messagebox.showwarning(
                title="Clipboard is empty",
                message="Copy article text to the clipboard first.",
            )
            return False

        normalized_text = clipboard_text.strip()
        if not normalized_text:
            messagebox.showwarning(
                title="Clipboard is empty",
                message="Clipboard text is empty or whitespace only.",
            )
            return False

        self.input_text.delete("1.0", "end")
        self.input_text.insert("1.0", normalized_text)
        self.status_var.set("Pasted article text from the clipboard.")
        self.input_text.focus_set()
        return True

    def _paste_and_run(self) -> None:
        if self._paste_clipboard():
            self._start_prediction()

    def _clear_results(self) -> None:
        for row_id in self.results.get_children():
            self.results.delete(row_id)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )
    root = tk.Tk()
    ttk.Style(root).theme_use("vista")
    TopicMatcherApp(root)
    root.mainloop()
