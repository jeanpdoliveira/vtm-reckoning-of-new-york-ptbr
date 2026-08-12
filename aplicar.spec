# PyInstaller — gera o executável único para Windows.
# Compilado pelo GitHub Actions num runner Windows (ver .github/workflows).
#
#   pyinstaller aplicar.spec

from PyInstaller.utils.hooks import collect_all

# UnityPy traz binários nativos e um arquivo de tipos (uncompressed.tpk);
# sem coletar tudo, o executável quebra só na hora de abrir o jogo.
datas, binaries, hiddenimports = collect_all("UnityPy")

datas += [("dados/traducoes.json", "dados")]

a = Analysis(
    ["aplicar.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports + [
        "vtmptbr", "vtmptbr.i2", "vtmptbr.jogo", "vtmptbr.catalogo",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "numpy.testing", "pytest"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Traducao-ptBR-Reckoning-of-New-York",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,          # precisa de console: o programa é interativo
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
