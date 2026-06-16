# -*- mode: python ; coding: utf-8 -*-
"""
Spec PyInstaller per il Convertitore in Markdown.

Costruisce una build "onedir" (cartella in dist/ConvertitoreMarkdown) che poi
l'installer Inno Setup impacchetta in un unico setup.exe.

Build:  .venv\Scripts\pyinstaller.exe marchitdaun.spec --noconfirm
"""

from PyInstaller.utils.hooks import collect_all

datas = []
binaries = []
hiddenimports = []

# Pacchetti che portano dati/binari non rilevati automaticamente:
# - magika + onnxruntime: modello ONNX per riconoscere il tipo di file
# - tkinterdnd2: librerie native tkdnd per il drag & drop
# - pdfminer: tabelle CMap per i PDF
# - markitdown / markdownify: per sicurezza raccogliamo tutti i sottomoduli
for pkg in ("magika", "onnxruntime", "tkinterdnd2", "pdfminer", "markitdown", "markdownify"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h

a = Analysis(
    ["app/gui.py"],
    pathex=["app"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest", "hatch"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ConvertitoreMarkdown",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,          # app con finestra, nessun terminale
    disable_windowed_traceback=False,
    icon=None,              # qui si potra' mettere un'icona .ico
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="ConvertitoreMarkdown",
)
