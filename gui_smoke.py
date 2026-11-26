import tempfile,time,tkinter as tk
from pathlib import Path
from PIL import Image
from app import App
with tempfile.TemporaryDirectory() as folder:
    base=Path(folder)
    source=base/'test.png'
    Image.new('RGBA',(10,10),(120,60,30,70)).save(source)
    root=tk.Tk()
    root.withdraw()
    ui=App(root)
    ui.files=[str(source)]
    ui.folder.set(str(base/'out'))
    ui.refresh()
    ui.start()
    assert str(ui.go['state']) == 'disabled'
    deadline=time.monotonic()+15
    while ui.running and time.monotonic()<deadline:
        root.update()
        time.sleep(.02)
    assert not ui.running, 'GUI worker timed out'
    assert (base/'out'/'test.png').exists()
    assert '1 saved, 0 not converted' in ui.status.get(),ui.status.get()
    assert str(ui.go['state'])=='normal'
    print('GUI Go flow passed: worker, progress, saved output, controls restored; window remained hidden.')
    root.destroy()
