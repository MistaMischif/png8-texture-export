"""Native local file-selection shell. No network or Photoshop dependency."""
import queue
import threading
import json
import sys
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from png8 import batch, VERSION

class App:
    def __init__(self, root):
        self.root, self.files, self.running = root, [], False
        self.events = queue.Queue()
        root.title(f'COLTRAN · PNG-8 Texture Export · {VERSION}')
        root.geometry('820x760')
        root.minsize(650, 650)
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.folder = tk.StringVar()
        self.folder_changed = False
        self.setting_default_folder = False
        self.folder.trace_add('write', self.folder_edited)
        self.overwrite = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value='Select PNG files and an output folder to begin.')
        tabs = ttk.Notebook(root)
        tabs.pack(fill='both', expand=True)
        frame = ttk.Frame(tabs, padding=24)
        tabs.add(frame, text='Convert textures')
        support = ttk.Frame(tabs, padding=28)
        tabs.add(support, text='Donate')
        ttk.Label(support, text='Enjoy the tool? Pass some good back.', font=('Segoe UI', 18, 'bold'), wraplength=700).pack(anchor='w', pady=(0, 16))
        ttk.Label(support, text='PNG-8 Texture Export is a free gift from COLTRAN Studios.\nDonations are optional. Every feature is available to everyone.', wraplength=700).pack(anchor='w', pady=(0, 20))
        config_dir = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).parent
        try:
            links = json.loads((config_dir / 'donations.json').read_text(encoding='utf-8'))['links']
        except (OSError, ValueError, KeyError):
            links = []
        valid_links = [link for link in links if isinstance(link, dict) and isinstance(link.get('url'), str)
                       and link['url'].startswith('https://') and isinstance(link.get('label'), str)] if isinstance(links, list) else []
        for link in valid_links:
            ttk.Button(support, text=link['label'], command=lambda url=link['url']: webbrowser.open(url)).pack(anchor='w', fill='x', pady=6, ipady=8)
        if not valid_links:
            ttk.Label(support, text='Donation links will be added here. Thank you for supporting the work.', wraplength=700).pack(anchor='w', pady=10)
        ttk.Label(support, text='Payment buttons open the chosen service in your browser.\nThe app does not collect payment information.', wraplength=700).pack(anchor='w', pady=(24, 8))
        ttk.Label(support, text='COLTRAN Studios · Games and the tools behind them', font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=14)
        ttk.Label(frame, text='PNG-8 Texture Export', font=('Segoe UI', 22, 'bold')).pack(anchor='w')
        ttk.Label(frame, text='Select files. Choose a destination. Go.', font=('Segoe UI', 11)).pack(anchor='w', pady=(3, 18))
        row = ttk.Frame(frame)
        row.pack(fill='x')
        self.select = ttk.Button(row, text='Select PNG files…', command=self.choose_files)
        self.select.pack(side='left')
        self.clear = ttk.Button(row, text='Clear selection', command=self.clear_files)
        self.clear.pack(side='left', padx=8)
        self.count = ttk.Label(row, text='0 files')
        self.count.pack(side='right')
        self.list = tk.Listbox(frame, height=8, font=('Segoe UI', 10), selectmode='extended')
        self.list.pack(fill='both', expand=True, pady=(10, 16))
        self.overwrite_box = ttk.Checkbutton(frame, text='Overwrite original files',
                                            variable=self.overwrite, command=self.update_mode)
        self.overwrite_box.pack(anchor='w', pady=(0, 10))
        ttk.Label(frame, text='Output folder').pack(anchor='w')
        row = ttk.Frame(frame)
        row.pack(fill='x', pady=(5, 8))
        self.entry = ttk.Entry(row, textvariable=self.folder)
        self.entry.pack(side='left', fill='x', expand=True)
        self.browse = ttk.Button(row, text='Choose folder…', command=self.choose_folder)
        self.browse.pack(side='left', padx=(8, 0))
        self.mode_note = ttk.Label(frame, text='Original files stay untouched. Existing output files are never overwritten.', wraplength=730)
        self.mode_note.pack(anchor='w')
        self.go = ttk.Button(frame, text='Go', command=self.start)
        self.go.pack(anchor='e', ipadx=38, ipady=8, pady=14)
        self.progress = ttk.Progressbar(frame, mode='determinate')
        self.progress.pack(fill='x')
        ttk.Label(frame, textvariable=self.status, wraplength=730).pack(anchor='w', pady=8)
        self.log = tk.Text(frame, height=6, wrap='word', state='disabled', font=('Consolas', 9))
        self.log.pack(fill='both', expand=True)
        ttk.Label(frame, text=f'COLTRAN Studios · Community gift · Local processing · v{VERSION}').pack(anchor='w', pady=(8, 0))
        root.after(100, self.poll)

    def choose_files(self):
        paths = filedialog.askopenfilenames(title='Select PNG textures', filetypes=[('PNG images', '*.png *.PNG')])
        if paths and not self.folder_changed:
            self.setting_default_folder = True
            self.folder.set(str(Path(paths[0]).parent))
            self.setting_default_folder = False
        self.files = list(dict.fromkeys(self.files + list(paths)))
        self.refresh()

    def folder_edited(self, *_):
        if not self.setting_default_folder:
            self.folder_changed = True

    def update_mode(self):
        enabled = not self.running and not self.overwrite.get()
        for widget in (self.entry, self.browse):
            widget.configure(state='normal' if enabled else 'disabled')
        self.mode_note.configure(text=('Replaces selected originals directly. No backups or duplicate originals.'
                                      if self.overwrite.get() else
                                      'Original files stay untouched. Existing output files are never overwritten.'))

    def clear_files(self):
        self.files = []
        self.refresh()

    def refresh(self):
        self.list.delete(0, 'end')
        for path in self.files:
            self.list.insert('end', path)
        self.count.config(text=f'{len(self.files)} files')

    def choose_folder(self):
        folder = filedialog.askdirectory(title='Choose output folder')
        if folder:
            self.folder.set(folder)

    def start(self):
        if self.running:
            return
        if not self.files or (not self.overwrite.get() and not self.folder.get().strip()):
            messagebox.showinfo('Choose files and destination', 'Select PNG files, then choose an output folder or Overwrite original files.')
            return
        self.running = True
        for widget in (self.select, self.clear, self.entry, self.browse, self.go, self.overwrite_box):
            widget.configure(state='disabled')
        self.progress.configure(value=0, maximum=len(self.files))
        self.status.set('Converting locally…')
        self.log.configure(state='normal')
        self.log.delete('1.0', 'end')
        self.log.configure(state='disabled')
        files, output = list(self.files), self.folder.get().strip()
        overwrite = self.overwrite.get()
        def worker():
            try:
                results, report = batch(files, output, lambda r: self.events.put(('file', r)), overwrite_original=overwrite)
                self.events.put(('done', (results, report)))
            except Exception as exc:
                self.events.put(('error', str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        while not self.events.empty():
            kind, value = self.events.get_nowait()
            if kind == 'file':
                self.progress['value'] += 1
                line = f"{Path(value['source']).name}: "
                line += 'saved; transparency verified' if value['status'] == 'converted' else value['error']
                self.log.configure(state='normal')
                self.log.insert('end', line + '\n')
                self.log.see('end')
                self.log.configure(state='disabled')
            else:
                self.running = False
                for widget in (self.select, self.clear, self.entry, self.browse, self.go, self.overwrite_box):
                    widget.configure(state='normal')
                self.update_mode()
                if kind == 'done':
                    results, report = value
                    good = sum(r['status'] == 'converted' for r in results)
                    self.status.set(f'Done: {good} saved, {len(results)-good} not converted. Report: {report}')
                else:
                    self.status.set('Conversion failed: ' + value)
        self.root.after(100, self.poll)

    def close(self):
        if self.running:
            messagebox.showinfo('Conversion in progress', 'Please wait for the current batch to finish.')
        else:
            self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
