# Build the Windows package

Use Windows x64 and Python 3.11 with Tk.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-build.txt
.venv\Scripts\python -m unittest test_png8.py
.venv\Scripts\python -m PyInstaller --noconfirm --onedir --windowed --noupx --name PNG8-Texture-Export launcher.py
```

Distribute the entire `dist/PNG8-Texture-Export` directory, including `_internal`,
with README and third-party notices. Never distribute a lone executable from an
onedir build. The executable is not code-signed in this release.

To exercise the bundled app without displaying a window:

```powershell
$test = Start-Process dist/PNG8-Texture-Export/PNG8-Texture-Export.exe -ArgumentList '--self-test', 'packaged-test.json' -Wait -PassThru
Get-Content packaged-test.json
```

This test uses synthetic temporary files. It does not touch user textures.
