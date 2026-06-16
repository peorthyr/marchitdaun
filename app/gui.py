"""
Interfaccia grafica desktop per convertire documenti in Markdown.

Uso pensato per i colleghi: si trascinano i file nella finestra (oppure si
usa "Aggiungi file"), si clicca "Converti" e si ottengono i .md.

Tecnologia: Tkinter (incluso in Python, nessuna installazione extra).
Il drag & drop usa tkinterdnd2 se disponibile; in caso contrario il
programma funziona comunque tramite i pulsanti.
"""

from __future__ import annotations

import queue
import threading
from pathlib import Path
from tkinter import (
    Tk, StringVar, BooleanVar, END, filedialog, messagebox,
)
from tkinter import ttk
import tkinter as tk

from converter import DocumentConverter, ConversionResult, is_supported

# --- Drag & drop opzionale -------------------------------------------------
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD  # type: ignore
    _DND_AVAILABLE = True
except Exception:  # libreria non installata: si usa solo lo "Sfoglia"
    _DND_AVAILABLE = False


APP_TITLE = "Convertitore in Markdown (per l'IA)"


class App:
    def __init__(self) -> None:
        # Root window: TkinterDnD se possibile, altrimenti Tk normale.
        self.root = TkinterDnD.Tk() if _DND_AVAILABLE else Tk()
        self.root.title(APP_TITLE)
        self.root.geometry("720x560")
        self.root.minsize(620, 480)

        self.converter = DocumentConverter()
        self.files: list[Path] = []

        # Opzioni
        self.use_source_dir = BooleanVar(value=True)
        self.output_dir = StringVar(value="")
        self.status = StringVar(value="Pronto.")

        # Coda per ricevere aggiornamenti dal thread di conversione
        self._events: "queue.Queue[tuple]" = queue.Queue()

        self._build_ui()
        self.root.after(100, self._drain_events)

        # Auto-test: se la variabile d'ambiente e' impostata, la finestra si
        # chiude da sola. Serve per verificare che l'app (anche compilata in
        # .exe) si avvii senza errori, senza intervento manuale.
        import os
        if os.environ.get("MARCHITDAUN_SELFTEST"):
            self.root.after(1500, self.root.destroy)

    # ---------------------------------------------------------------- UI
    def _build_ui(self) -> None:
        pad = {"padx": 10, "pady": 6}

        # Area drop / istruzioni
        top = ttk.Frame(self.root)
        top.pack(fill="x", **pad)

        hint = (
            "Trascina qui i file da convertire"
            if _DND_AVAILABLE
            else "Usa 'Aggiungi file...' per scegliere i documenti"
        )
        self.drop = tk.Label(
            top,
            text=f"⬇  {hint}\n(PDF, Word, PowerPoint, Excel, HTML, CSV, e altri)",
            relief="ridge",
            bd=2,
            height=4,
            bg="#f3f4f6",
            fg="#374151",
        )
        self.drop.pack(fill="x")
        if _DND_AVAILABLE:
            self.drop.drop_target_register(DND_FILES)
            self.drop.dnd_bind("<<Drop>>", self._on_drop)

        # Pulsanti gestione lista
        btns = ttk.Frame(self.root)
        btns.pack(fill="x", **pad)
        ttk.Button(btns, text="Aggiungi file...", command=self._add_files).pack(side="left")
        ttk.Button(btns, text="Aggiungi cartella...", command=self._add_folder).pack(side="left", padx=6)
        ttk.Button(btns, text="Rimuovi selezionati", command=self._remove_selected).pack(side="left")
        ttk.Button(btns, text="Svuota", command=self._clear).pack(side="left", padx=6)

        # Lista file
        list_frame = ttk.LabelFrame(self.root, text="File da convertire")
        list_frame.pack(fill="both", expand=True, **pad)
        self.listbox = tk.Listbox(list_frame, selectmode="extended")
        self.listbox.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)
        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        sb.pack(side="right", fill="y", pady=6)
        self.listbox.config(yscrollcommand=sb.set)

        # Opzioni output
        out = ttk.LabelFrame(self.root, text="Dove salvare i file .md")
        out.pack(fill="x", **pad)
        ttk.Radiobutton(
            out, text="Accanto al file originale", variable=self.use_source_dir,
            value=True, command=self._toggle_output,
        ).pack(anchor="w", padx=8, pady=(6, 0))
        row = ttk.Frame(out)
        row.pack(fill="x", padx=8, pady=(0, 6))
        ttk.Radiobutton(
            row, text="In questa cartella:", variable=self.use_source_dir,
            value=False, command=self._toggle_output,
        ).pack(side="left")
        self.out_entry = ttk.Entry(row, textvariable=self.output_dir)
        self.out_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.out_btn = ttk.Button(row, text="Scegli...", command=self._choose_output)
        self.out_btn.pack(side="left")
        self._toggle_output()

        # Azione + stato
        action = ttk.Frame(self.root)
        action.pack(fill="x", **pad)
        self.convert_btn = ttk.Button(action, text="Converti", command=self._start_conversion)
        self.convert_btn.pack(side="left")
        self.progress = ttk.Progressbar(action, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True, padx=10)

        ttk.Label(self.root, textvariable=self.status, anchor="w").pack(fill="x", padx=10)

        # Log
        log_frame = ttk.LabelFrame(self.root, text="Risultato")
        log_frame.pack(fill="both", expand=True, **pad)
        self.log = tk.Text(log_frame, height=6, state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True, padx=6, pady=6)

    # ----------------------------------------------------------- handlers
    def _on_drop(self, event) -> None:
        # event.data e' una stringa con i percorsi, eventualmente tra graffe.
        paths = self.root.tk.splitlist(event.data)
        self._add_paths(paths)

    def _add_files(self) -> None:
        paths = filedialog.askopenfilenames(title="Scegli i file da convertire")
        self._add_paths(paths)

    def _add_folder(self) -> None:
        folder = filedialog.askdirectory(title="Scegli una cartella")
        if not folder:
            return
        files = [p for p in Path(folder).rglob("*") if p.is_file()]
        self._add_paths(files)

    def _add_paths(self, paths) -> None:
        added = 0
        skipped = 0
        for p in paths:
            path = Path(p)
            if path.is_dir():
                self._add_paths(list(path.rglob("*")))
                continue
            if not path.is_file():
                continue
            if not is_supported(path):
                skipped += 1
                continue
            if path not in self.files:
                self.files.append(path)
                self.listbox.insert(END, str(path))
                added += 1
        msg = f"Aggiunti {added} file."
        if skipped:
            msg += f" {skipped} ignorati (formato non supportato)."
        self.status.set(msg)

    def _remove_selected(self) -> None:
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)
            del self.files[i]
        self.status.set("Rimossi i file selezionati.")

    def _clear(self) -> None:
        self.listbox.delete(0, END)
        self.files.clear()
        self.status.set("Lista svuotata.")

    def _toggle_output(self) -> None:
        state = "disabled" if self.use_source_dir.get() else "normal"
        self.out_entry.config(state=state)
        self.out_btn.config(state=state)

    def _choose_output(self) -> None:
        folder = filedialog.askdirectory(title="Cartella di destinazione")
        if folder:
            self.output_dir.set(folder)

    # --------------------------------------------------------- conversion
    def _start_conversion(self) -> None:
        if not self.files:
            messagebox.showinfo(APP_TITLE, "Aggiungi prima dei file da convertire.")
            return

        output_dir = None
        if not self.use_source_dir.get():
            out = self.output_dir.get().strip()
            if not out:
                messagebox.showwarning(APP_TITLE, "Scegli la cartella di destinazione.")
                return
            output_dir = out

        self.convert_btn.config(state="disabled")
        self.progress.config(maximum=len(self.files), value=0)
        self._log_clear()
        self.status.set("Conversione in corso...")

        files = list(self.files)
        thread = threading.Thread(
            target=self._worker, args=(files, output_dir), daemon=True,
        )
        thread.start()

    def _worker(self, files, output_dir) -> None:
        def on_progress(i: int, total: int, res: ConversionResult) -> None:
            self._events.put(("progress", i, total, res))

        try:
            self.converter.convert_many(
                files, output_dir, overwrite=True, on_progress=on_progress,
            )
            self._events.put(("done", None, None, None))
        except Exception as exc:  # noqa: BLE001
            self._events.put(("fatal", str(exc), None, None))

    def _drain_events(self) -> None:
        try:
            while True:
                kind, a, b, res = self._events.get_nowait()
                if kind == "progress":
                    self.progress.config(value=a)
                    self._log(res.status_line)
                elif kind == "done":
                    self._finish()
                elif kind == "fatal":
                    self._log(f"Errore grave: {a}")
                    self._finish()
        except queue.Empty:
            pass
        self.root.after(100, self._drain_events)

    def _finish(self) -> None:
        self.convert_btn.config(state="normal")
        self.status.set("Conversione completata.")

    # --------------------------------------------------------------- log
    def _log(self, line: str) -> None:
        self.log.config(state="normal")
        self.log.insert(END, line + "\n")
        self.log.see(END)
        self.log.config(state="disabled")

    def _log_clear(self) -> None:
        self.log.config(state="normal")
        self.log.delete("1.0", END)
        self.log.config(state="disabled")

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    # Auto-test di conversione (per verificare il build .exe end-to-end):
    # se impostata, converte il file indicato, scrive l'esito in un .txt e esce.
    import os
    test_in = os.environ.get("MARCHITDAUN_SELFTEST_CONVERT")
    if test_in:
        from converter import DocumentConverter
        out_dir = os.environ.get("MARCHITDAUN_SELFTEST_OUT") or os.path.dirname(test_in)
        res = DocumentConverter().convert_file(test_in, out_dir)
        with open(os.path.join(out_dir, "_selftest_result.txt"), "w", encoding="utf-8") as f:
            f.write(res.status_line + "\n")
            if res.ok and res.output:
                f.write(res.output.read_text(encoding="utf-8")[:200])
        return

    App().run()


if __name__ == "__main__":
    main()
