# -*- mode: python -*-

block_cipher = None

a = Analysis(
    ['menu.py'],  # Tu archivo principal
    pathex=['.'],  # Ajustar la ruta con barras diagonales
    binaries=[],
    datas=[
        ('utility/*.png', 'utility'),  # Incluye los archivos PNG desde la carpeta 'utility'
        ('512x512.ico', '.')  # Incluye el ícono en el directorio raíz
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='remap_menu',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Agregar la coma faltante aquí
    console=False,  # Ocultar la consola
    icon='512x512.ico'
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='remap_menu'
)
