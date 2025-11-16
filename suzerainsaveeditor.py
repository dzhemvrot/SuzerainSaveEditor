import json
import re
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

# Global variables
current_file = None
data = None
d = None
entry = None
all_keys = []

def about():
    messagebox.showinfo("Info", "Suzerain Save Editor\nWritten by dzhemvrot.\n2025.")

def parse_vars(var_str):
    var_str = var_str.strip()
    if var_str.startswith("Variable="):
        var_str = var_str[9:]
    if var_str.endswith(";"):
        var_str = var_str[:-1]
    var_str = var_str.strip()[1:-1]  # remove outer {}
    pattern = r'\[\"(.*?)\"\]=(.*?)(?=,\s*\[\"|$)'
    matches = re.findall(pattern, var_str, re.DOTALL)
    parsed_dict = {}
    for key, val in matches:
        parsed_dict[key.strip()] = val.strip()
    return parsed_dict

def build_vars(parsed_dict):
    parts = []
    for k, v in sorted(parsed_dict.items()):
        parts.append(f'[\"{k}\"]={v}')
    inner = ', '.join(parts)
    return f"Variable={{{inner}}};"

def open_file():
    global current_file, data, d, all_keys
    filepath = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
    if not filepath:
        return
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    var_str = data.get('variables', '')
    d = parse_vars(var_str)
    all_keys = sorted(d.keys())
    populate_tree(all_keys)
    current_file = filepath

def save_file():
    global current_file, data, d
    if not current_file:
        filepath = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if not filepath:
            return
    else:
        filepath = current_file
    if d is not None and data is not None:
        var_str = build_vars(d)
        data['variables'] = var_str
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

def edit_cell(event):
    global entry
    if entry:
        return
    item = tree.identify_row(event.y)
    if not item:
        return
    column = tree.identify_column(event.x)
    if column != '#2':  # Only edit value column
        return
    x, y, width, height = tree.bbox(item, column)
    current_value = tree.set(item, 'value')
    entry = ttk.Entry(root)
    entry.place(x=x, y=y, width=width, height=height)
    entry.insert(0, current_value)
    entry.select_range(0, tk.END)
    entry.focus()

    def finish_edit(*args):
        global entry
        new_val = entry.get()
        tree.set(item, 'value', new_val)
        key = tree.set(item, 'key')
        d[key] = new_val
        entry.destroy()
        entry = None

    entry.bind('<Return>', finish_edit)
    entry.bind('<FocusOut>', finish_edit)

def populate_tree(keys):
    # Clear tree
    for i in tree.get_children():
        tree.delete(i)
    # Populate tree
    for k in keys:
        tree.insert('', 'end', values=(k, d[k]))

def filter_tree(event):
    search_text = search_entry.get().lower()
    if not search_text:
        populate_tree(all_keys)
        return
    filtered_keys = [k for k in all_keys if search_text in k.lower()]
    populate_tree(filtered_keys)

def show_file_data():
    if data is None:
        messagebox.showinfo("Info", "No file loaded.")
        return
    # Create a new window
    data_win = tk.Toplevel(root)
    data_win.title("File Data")
    data_win.geometry("600x400")
    
    # Text widget
    text = tk.Text(data_win, wrap='word')
    text.pack(fill='both', expand=True)
    
    # Scrollbar
    vsb = ttk.Scrollbar(data_win, orient="vertical", command=text.yview)
    vsb.pack(side='right', fill='y')
    text.configure(yscrollcommand=vsb.set)
    
    # Prepare data without 'variables'
    data_copy = data.copy()
    data_copy.pop('variables', None)
    pretty_data = json.dumps(data_copy, indent=2)
    text.insert('end', pretty_data)
    text.config(state='disabled')

# Create GUI
root = tk.Tk()
root.title("Suzerain Save Editor")
root.geometry("800x600")

# Menu
menubar = tk.Menu(root)
filemenu = tk.Menu(menubar, tearoff=0)
filemenu.add_command(label="Open", command=open_file)
filemenu.add_command(label="Save", command=save_file)
filemenu.add_separator()
filemenu.add_command(label="Exit", command=root.quit)
menubar.add_cascade(label="File", menu=filemenu)

viewmenu = tk.Menu(menubar, tearoff=0)
viewmenu.add_command(label="Show File Data", command=show_file_data)
menubar.add_cascade(label="View", menu=viewmenu)

aboutmenu = tk.Menu(menubar, tearoff=0)
menubar.add_command(label="About", command=about)

root.config(menu=menubar)

# Search bar
search_frame = tk.Frame(root)
search_frame.pack(fill='x', padx=5, pady=5)
tk.Label(search_frame, text="Search:").pack(side='left')
search_entry = ttk.Entry(search_frame)
search_entry.pack(side='left', fill='x', expand=True)
search_entry.bind('<KeyRelease>', filter_tree)

# Treeview
tree = ttk.Treeview(root, columns=('key', 'value'), show='headings')
tree.heading('key', text='Key')
tree.heading('value', text='Value')
tree.column('key', width=400)
tree.column('value', width=200)

vsb = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=vsb.set)

tree.pack(side='left', fill='both', expand=True)
vsb.pack(side='right', fill='y')

# Bind double-click for editing
tree.bind('<Double-1>', edit_cell)

root.mainloop()
