import os

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(SPEC)))
ICONO = os.path.join(RAIZ, "build", "antrapp.ico")

datas = [
    ("aplicacion/plantillas", "aplicacion/plantillas"),
    ("aplicacion/estaticos", "aplicacion/estaticos"),
]
datas += collect_data_files("xhtml2pdf")
datas += collect_data_files("reportlab")
datas += collect_data_files("matplotlib")

hiddenimports = [
    "uvicorn.logging",
    "uvicorn.loops.auto",
    "uvicorn.loops.asyncio",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.http.h11_impl",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan.on",
    "uvicorn.lifespan.off",
    "webview",
    "webview.platforms.winforms",
    "webview.platforms.edgechromium",
]
hiddenimports += collect_submodules("xhtml2pdf")


a = Analysis(
    ["run.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AntrApp",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    icon=ICONO if os.path.exists(ICONO) else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="AntrApp",
)
