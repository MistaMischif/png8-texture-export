"""Packaged app entry point; --self-test runs a hidden synthetic smoke test."""
import sys

def self_test():
    import json
    import tempfile
    import time
    import tkinter as tk
    from pathlib import Path
    from PIL import Image
    from app import App
    from png8 import chunks
    report = Path(sys.argv[sys.argv.index('--self-test') + 1])
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / 'synthetic.png'
        im = Image.new('RGBA', (256, 1))
        im.putdata([(40, 120, 200, alpha) for alpha in range(256)])
        im.save(source, icc_profile=b'test-only')
        root = tk.Tk()
        root.withdraw()
        app = App(root)
        app.files = [str(source)]
        app.overwrite.set(True)
        app.update_mode()
        app.start()
        deadline = time.monotonic() + 30
        while app.running and time.monotonic() < deadline:
            root.update()
            time.sleep(.02)
        assert not app.running and '1 saved, 0 not converted' in app.status.get(), app.status.get()
        with Image.open(source) as result:
            assert result.mode == 'P'
            assert result.convert('RGBA').tobytes() == im.tobytes()
        assert not (source.parent / '.png8-backups').exists()
        assert list(source.parent.glob('*.png')) == [source]
        assert set(t for t, _ in chunks(source)) == {'IHDR','PLTE','tRNS','IDAT','IEND'}
        root.destroy()
    report.write_text(json.dumps({'passed': True, 'checks': ['bundled Tk', 'GUI Go worker', 'indexed PNG-8', 'all 256 alpha levels', 'metadata removed', 'overwrite without backups']}), encoding='utf-8')

if __name__ == '__main__':
    if '--self-test' in sys.argv:
        self_test()
    else:
        import tkinter as tk
        from app import App
        root = tk.Tk()
        App(root)
        root.mainloop()
