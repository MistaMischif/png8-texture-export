import tkinter as tk
from unittest.mock import patch
from app import App
root=tk.Tk(); root.withdraw()
app=App(root)
with patch('app.filedialog.askopenfilenames',return_value=['C:/textures/one.png']):
    app.choose_files()
assert app.folder.get().replace('\\','/')=='C:/textures'
app.folder.set('C:/chosen')
with patch('app.filedialog.askopenfilenames',return_value=['C:/other/two.png']):
    app.choose_files()
assert app.folder.get()=='C:/chosen'
root.destroy()
print('Source-folder default and user-chosen folder retention passed.')
