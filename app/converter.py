"""
Core di conversione documenti -> Markdown.

Questo modulo NON contiene interfaccia grafica: si occupa solo della logica.
In questo modo possiamo riusarlo dalla GUI, da riga di comando o (in futuro)
da un servizio web, senza duplicare codice.

ESTENSIONI FUTURE (gancio gia' pronto):
    Il parametro `post_processors` di `convert_file` accetta una lista di
    funzioni che ricevono il testo Markdown e lo restituiscono modificato.
    Qui potremo agganciare, quando vorremo:
      - OCR delle immagini
      - una "ripulitura" o sintesi via Claude Code / Codex / abbonamento IA
    senza toccare il resto del programma.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Sequence

from markitdown import MarkItDown

# Un post-processor e' una funzione che prende il Markdown e ne restituisce
# una versione modificata. Per ora la lista e' vuota: e' il punto in cui
# in futuro aggancieremo OCR / IA.
PostProcessor = Callable[[str], str]


@dataclass
class ConversionResult:
    """Esito della conversione di un singolo file."""

    source: Path
    output: Path | None = None
    ok: bool = False
    error: str | None = None

    @property
    def status_line(self) -> str:
        if self.ok:
            return f"OK   {self.source.name}  ->  {self.output.name}"
        return f"ERR  {self.source.name}  ({self.error})"


# Estensioni che MarkItDown sa gestire con i converter locali installati.
# Serve solo per filtrare i file trascinati / selezionati e dare un avviso utile.
SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx", ".doc",
    ".pptx", ".ppt",
    ".xlsx", ".xls",
    ".csv", ".json", ".xml",
    ".html", ".htm",
    ".msg",          # Outlook
    ".epub",
    ".zip",
    ".txt", ".md",
}


def is_supported(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS


class DocumentConverter:
    """
    Wrapper attorno a MarkItDown.

    Tutta la configurazione "locale" vive qui. Quando vorremo aggiungere
    l'IA bastera' passare un llm_client a MarkItDown e/o dei post_processors.
    """

    def __init__(self) -> None:
        # enable_plugins=False -> resta tutto offline e prevedibile.
        self._md = MarkItDown(enable_plugins=False)

    def convert_file(
        self,
        source: str | Path,
        output_dir: str | Path | None = None,
        *,
        overwrite: bool = True,
        post_processors: Sequence[PostProcessor] = (),
        reserved: set[Path] | None = None,
    ) -> ConversionResult:
        """
        Converte un singolo file in un .md affiancato (o in output_dir).

        `reserved` (usato da convert_many) tiene traccia dei .md gia' prodotti
        in questo batch: serve a evitare che file con lo stesso nome ma
        estensione diversa (report.pdf e report.docx) si sovrascrivano.
        """
        source = Path(source)
        result = ConversionResult(source=source)

        if not source.exists():
            result.error = "file non trovato"
            return result

        target_dir = Path(output_dir) if output_dir else source.parent
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / (source.stem + ".md")

        # Disambigua se collide con un output gia' prodotto in questo batch,
        # oppure con un file esistente quando non vogliamo sovrascrivere.
        collides_in_batch = reserved is not None and target in reserved
        if collides_in_batch:
            # Mantieni traccia dell'estensione originale: report.pdf -> report.pdf.md
            target = target_dir / (source.name + ".md")
        if target in (reserved or set()) or (target.exists() and not overwrite):
            target = _unique_path(target)

        try:
            conversion = self._md.convert(str(source))
            text = conversion.text_content or ""

            for proc in post_processors:
                text = proc(text)

            target.write_text(text, encoding="utf-8")
            result.output = target
            result.ok = True
            if reserved is not None:
                reserved.add(target)
        except Exception as exc:  # noqa: BLE001 - vogliamo un messaggio leggibile
            result.error = str(exc) or exc.__class__.__name__

        return result

    def convert_many(
        self,
        sources: Iterable[str | Path],
        output_dir: str | Path | None = None,
        *,
        overwrite: bool = True,
        post_processors: Sequence[PostProcessor] = (),
        on_progress: Callable[[int, int, ConversionResult], None] | None = None,
    ) -> list[ConversionResult]:
        """
        Converte piu' file. `on_progress(indice, totale, risultato)` viene
        chiamato dopo ogni file: la GUI lo usa per aggiornare la barra/log.
        """
        sources = [Path(s) for s in sources]
        total = len(sources)
        results: list[ConversionResult] = []
        reserved: set[Path] = set()

        for i, src in enumerate(sources, start=1):
            res = self.convert_file(
                src,
                output_dir,
                overwrite=overwrite,
                post_processors=post_processors,
                reserved=reserved,
            )
            results.append(res)
            if on_progress:
                on_progress(i, total, res)

        return results


def _unique_path(path: Path) -> Path:
    """Restituisce un percorso libero aggiungendo (1), (2), ... se serve."""
    stem, suffix, parent = path.stem, path.suffix, path.parent
    n = 1
    candidate = path
    while candidate.exists():
        candidate = parent / f"{stem} ({n}){suffix}"
        n += 1
    return candidate
