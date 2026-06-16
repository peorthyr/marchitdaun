# Convertitore in Markdown (per l'IA)

Piccolo programma desktop per **trasformare documenti in file Markdown (`.md`)**,
il formato che le intelligenze artificiali (ChatGPT, Claude, Gemini…) leggono
meglio. Utile per dare in pasto all'IA PDF, Word, Excel, PowerPoint ecc.

Funziona **tutto in locale**: nessun file esce dal computer, niente account,
niente costi.

---

## Come si usa (uso quotidiano)

1. Doppio click su **`Avvia Convertitore.bat`**.
2. **Trascina** i documenti nella finestra (oppure usa *Aggiungi file…*).
3. Scegli dove salvare (di default accanto al file originale).
4. Premi **Converti**.

Per ogni documento ottieni un file `.md` con lo stesso nome.

### Formati supportati
PDF, Word (`.docx`), PowerPoint (`.pptx`), Excel (`.xlsx`, `.xls`),
HTML, CSV, JSON, XML, email Outlook (`.msg`), EPub, ZIP, testo.

---

## Prima installazione (una volta sola, su ogni PC)

Serve **Python 3.10 o superiore** installato
(da <https://www.python.org/downloads/>, ricordando di spuntare
*"Add Python to PATH"*).

Poi doppio click su **`Installa.bat`** e attendi la fine.
Da quel momento si usa solo `Avvia Convertitore.bat`.

---

## Come condividerlo con i colleghi

Copia l'intera cartella (su rete condivisa, chiavetta o zip).
Su ogni PC: prima `Installa.bat`, poi si usa `Avvia Convertitore.bat`.

> La cartella `.venv` può non essere copiabile tra PC diversi: se l'avvio dà
> errori, basta rilanciare `Installa.bat` sul nuovo computer.

---

## Struttura della cartella

```
marchitdaun/
├─ Avvia Convertitore.bat   ← avvio quotidiano
├─ Installa.bat             ← installazione iniziale (una volta)
├─ LEGGIMI.md              ← questo file
├─ requirements.txt         ← elenco librerie (markitdown da PyPI + tkinterdnd2)
├─ app/
│  ├─ gui.py                ← finestra del programma
│  └─ converter.py          ← motore di conversione (riutilizzabile)
└─ .venv/                   ← ambiente Python (creato da Installa.bat, non in git)
```

---

## Sviluppi futuri (già predisposti)

Il codice è organizzato per poter aggiungere in seguito, senza riscrivere:

- **OCR delle immagini** dentro i documenti (testo da scansioni/foto).
- **Pulizia/sintesi via IA** (es. tramite Claude Code o Codex con abbonamento,
  invece delle API a pagamento).

Il gancio è già pronto in `app/converter.py` (parametro `post_processors`):
sarà sufficiente aggiungere lì le nuove funzioni.
