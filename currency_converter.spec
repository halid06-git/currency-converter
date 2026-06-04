# currency_converter.spec
# Запуск сборки: python -m PyInstaller currency_converter.spec

from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

def gather(pkg):
    d, b, h = collect_all(pkg)
    return d, b, h

fastapi_d,   fastapi_b,   fastapi_h   = gather('fastapi')
uvicorn_d,   uvicorn_b,   uvicorn_h   = gather('uvicorn')
pydantic_d,  pydantic_b,  pydantic_h  = gather('pydantic')
anyio_d,     anyio_b,     anyio_h     = gather('anyio')
starlette_d, starlette_b, starlette_h = gather('starlette')
h11_d,       h11_b,       h11_h       = gather('h11')

all_datas    = fastapi_d + uvicorn_d + pydantic_d + anyio_d + starlette_d + h11_d
all_binaries = fastapi_b + uvicorn_b + pydantic_b + anyio_b + starlette_b + h11_b

all_hiddenimports = (
    fastapi_h + uvicorn_h + pydantic_h + anyio_h + starlette_h + h11_h
    + collect_submodules('uvicorn')
    + collect_submodules('fastapi')
    + collect_submodules('pydantic')
    + collect_submodules('anyio')
    + collect_submodules('starlette')
    + collect_submodules('h11')
    + collect_submodules('email')
    + collect_submodules('http')
    + collect_submodules('asyncio')
    + [
        # uvicorn internals
        'uvicorn.logging',
        'uvicorn.loops',
        'uvicorn.loops.auto',
        'uvicorn.loops.asyncio',
        'uvicorn.protocols',
        'uvicorn.protocols.http',
        'uvicorn.protocols.http.auto',
        'uvicorn.protocols.http.h11_impl',
        'uvicorn.protocols.websockets',
        'uvicorn.protocols.websockets.auto',
        'uvicorn.lifespan',
        'uvicorn.lifespan.on',
        # anyio asyncio backend
        'anyio._backends._asyncio',
        # PyQt5
        'PyQt5.sip',
        # multiprocessing freeze support
        'multiprocessing',
        'multiprocessing.freeze_support',
    ]
)

a = Analysis(
    ['launcher.py'],
    pathex=['.'],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=all_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'pandas'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CurrencyConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,           # без чёрного окна консоли
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='icon.ico',       # раскомментируй если нужна иконка
)
