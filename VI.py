import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math

# ============================================
# PROGRAM VISCOSITY INDEX CALCULATOR
# ============================================

db = sqlite3.connect("TBL_VI.db")
cursor = db.cursor()

# ============================================
# AMBIL DATA TABEL STANDARDS
# ============================================

data_standards = {}
cursor.execute('SELECT "Y(v100)", "L", "H" FROM standards')

for baris in cursor.fetchall():
    if baris[0] is not None and baris[1] is not None and baris[2] is not None:
        data_standards[float(baris[0])] = {"L": float(baris[1]), "H": float(baris[2])}

# ============================================
# KONFIGURASI FONT
# ============================================
FONT_LABEL = ('Arial', 12, 'bold')      # Font label input
FONT_ENTRY = ('Arial', 14)               # Font entry field (lebih besar)
FONT_UNIT = ('Arial', 11)                # Font unit (cSt)
FONT_TITLE = ('Arial', 16, 'bold')       # Font judul
FONT_SUBTITLE = ('Arial', 13)            # Font subtitle

# ============================================
# BUAT WINDOW
# ============================================

window = tk.Tk()
window.title("Viscosity Index Calculator - ASTM D2270")
window.geometry("700x550")  # Diperbesar untuk font yang lebih besar
window.resizable(False, False)

tk.Label(window, text="VISCOSITY INDEX CALCULATOR", font=FONT_TITLE).pack(pady=5)
tk.Label(window, text="ASTM D2270", font=FONT_SUBTITLE).pack()

# ============================================
# FRAME INPUT
# ============================================

frame_input = tk.LabelFrame(window, text="Input Data (Enter/Tab untuk pindah)", 
                            font=('Arial', 11, 'bold'), padx=15, pady=15)
frame_input.pack(padx=20, pady=10, fill=tk.X)

# Sample Name
tk.Label(frame_input, text="Sample Name:", font=FONT_LABEL).grid(row=0, column=0, sticky=tk.W, pady=8)
entry_sample = tk.Entry(frame_input, width=25, font=FONT_ENTRY)
entry_sample.grid(row=0, column=1, sticky=tk.W, padx=5)

# V40 dengan font besar
tk.Label(frame_input, text="V40 (@ 40°C):", font=FONT_LABEL).grid(row=1, column=0, sticky=tk.W, pady=8)
entry_v40 = tk.Entry(frame_input, width=15, font=FONT_ENTRY, justify='center')
entry_v40.grid(row=1, column=1, sticky=tk.W, padx=5)
tk.Label(frame_input, text="cSt", font=FONT_UNIT, fg='gray').grid(row=1, column=2, sticky=tk.W)

# V100 dengan font besar
tk.Label(frame_input, text="V100 (@ 100°C):", font=FONT_LABEL).grid(row=2, column=0, sticky=tk.W, pady=8)
entry_v100 = tk.Entry(frame_input, width=15, font=FONT_ENTRY, justify='center')
entry_v100.grid(row=2, column=1, sticky=tk.W, padx=5)
tk.Label(frame_input, text="cSt", font=FONT_UNIT, fg='gray').grid(row=2, column=2, sticky=tk.W)

# Label untuk menampilkan ID saat edit
label_id = tk.Label(frame_input, text="", fg="blue", font=('Arial', 10, 'italic'))
label_id.grid(row=3, column=1, sticky=tk.W, padx=5)

# ============================================
# FRAME HASIL
# ============================================

frame_hasil = tk.LabelFrame(window, text="Hasil", font=('Arial', 11, 'bold'), padx=15, pady=15)
frame_hasil.pack(padx=20, pady=10, fill=tk.X)

tk.Label(frame_hasil, text="VI Value:", font=FONT_LABEL).grid(row=0, column=0, sticky=tk.W, pady=5)
text_vi = tk.Entry(frame_hasil, width=12, font=FONT_ENTRY, state='readonly', justify='center')
text_vi.grid(row=0, column=1, sticky=tk.W, padx=5)

tk.Label(frame_hasil, text="Grade:", font=FONT_LABEL).grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
text_grade = tk.Entry(frame_hasil, width=15, font=FONT_ENTRY, state='readonly', justify='center')
text_grade.grid(row=0, column=3, sticky=tk.W)

tk.Label(frame_hasil, text="Notes:", font=FONT_LABEL).grid(row=1, column=0, sticky=tk.W, pady=5)
entry_notes = tk.Entry(frame_hasil, width=40, font=('Arial', 11))
entry_notes.grid(row=1, column=1, columnspan=3, sticky=tk.W, padx=5)

frame_tombol = tk.Frame(frame_hasil)
frame_tombol.grid(row=0, column=4, rowspan=2, padx=20)

# ============================================
# VARIABEL HASIL
# ============================================

hasil_temp = {}
edit_mode = False
current_edit_id = None

# ============================================
# FUNGSI HITUNG VI
# ============================================

def hitung_vi():
    try:
        v40 = float(entry_v40.get())
        v100 = float(entry_v100.get())
        
        if v100 <= 70:
            daftar_y = sorted(data_standards.keys())
            
            for i in range(len(daftar_y)-1):
                y1, y2 = daftar_y[i], daftar_y[i+1]
                
                if y1 <= v100 <= y2:
                    s1, s2 = data_standards[y1], data_standards[y2]
                    posisi = (v100 - y1) / (y2 - y1)
                    L = s1["L"] + (posisi * (s2["L"] - s1["L"]))
                    H = s1["H"] + (posisi * (s2["H"] - s1["H"]))
                    break
        else:
            L = 0.83531 * (v100**2) + 14.6731 * v100 - 216.246
            H = 0.16841 * (v100**2) + 11.8493 * v100 - 96.947
        
        if v40 >= H:
            vi = ((L - v40) / (L - H)) * 100
        else:
            n = (math.log10(H) - math.log10(v40)) / math.log10(v100)
            vi = ((10**n - 1) / 0.00715) + 100
        
        vi = round(vi)
        grade = "Low" if vi < 35 else "Medium" if vi < 80 else "High" if vi < 110 else "Very High"
        
        # Tampilkan hasil dengan font besar
        text_vi.config(state='normal')
        text_vi.delete(0, tk.END)
        text_vi.insert(0, str(vi))
        text_vi.config(state='readonly', fg='darkblue')
        
        text_grade.config(state='normal')
        text_grade.delete(0, tk.END)
        text_grade.insert(0, grade)
        text_grade.config(state='readonly', fg='darkgreen' if vi >= 80 else 'darkorange')
        
        hasil_temp.clear()
        hasil_temp['v40'] = v40
        hasil_temp['v100'] = v100
        hasil_temp['vi'] = vi
        hasil_temp['grade'] = grade
        hasil_temp['L'] = L
        hasil_temp['H'] = H
        
    except ValueError:
        messagebox.showerror("Error", "Masukkan angka yang valid!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ============================================
# FUNGSI RESET FORM
# ============================================

def reset_form():
    global edit_mode, current_edit_id
    
    entry_sample.delete(0, tk.END)
    entry_v40.delete(0, tk.END)
    entry_v100.delete(0, tk.END)
    entry_notes.delete(0, tk.END)
    
    text_vi.config(state='normal', fg='black')
    text_vi.delete(0, tk.END)
    text_vi.config(state='readonly')
    
    text_grade.config(state='normal', fg='black')
    text_grade.delete(0, tk.END)
    text_grade.config(state='readonly')
    
    label_id.config(text="")
    
    hasil_temp.clear()
    edit_mode = False
    current_edit_id = None
    entry_sample.focus()

# ============================================
# FUNGSI SIMPAN
# ============================================

def simpan_ke_db():
    global edit_mode, current_edit_id
    
    if not hasil_temp:
        messagebox.showwarning("Warning", "Hitung VI dulu!")
        return
    
    try:
        sample = entry_sample.get() or "Sample_Tanpa_Nama"
        notes = entry_notes.get()
        
        if edit_mode and current_edit_id:
            cursor.execute('''
                UPDATE samples 
                SET sample_name = ?, temperature_40c = ?, temperature_100c = ?, 
                    vi_value = ?, grade = ?, notes = ?
                WHERE id = ?
            ''', (sample, hasil_temp['v40'], hasil_temp['v100'], hasil_temp['vi'], 
                  hasil_temp['grade'], notes, current_edit_id))
            
            db.commit()
            messagebox.showinfo("Sukses", f"Data ID {current_edit_id} berhasil diupdate!")
        else:
            cursor.execute('''
                INSERT INTO samples (sample_name, temperature_40c, temperature_100c, vi_value, grade, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (sample, hasil_temp['v40'], hasil_temp['v100'], hasil_temp['vi'], hasil_temp['grade'], notes))
            
            db.commit()
            messagebox.showinfo("Sukses", "Data tersimpan!")
        
        reset_form()
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ============================================
# FUNGSI CARI DATA
# ============================================

def cari_data():
    win_cari = tk.Toplevel(window)
    win_cari.title("Cari Data Sample")
    win_cari.geometry("700x450")
    
    frame_search = tk.Frame(win_cari, padx=10, pady=10)
    frame_search.pack(fill=tk.X)
    
    tk.Label(frame_search, text="Cari Sample:", font=FONT_LABEL).pack(side=tk.LEFT)
    entry_cari = tk.Entry(frame_search, width=30, font=FONT_ENTRY)
    entry_cari.pack(side=tk.LEFT, padx=5)
    
    cols = ('ID', 'Sample', 'V40', 'V100', 'VI', 'Grade')
    tree = ttk.Treeview(win_cari, columns=cols, show='headings', height=12)
    
    # Style untuk treeview dengan font lebih besar
    style = ttk.Style()
    style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
    style.configure("Treeview", font=('Arial', 10), rowheight=25)
    
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=80 if col != 'Sample' else 180)
    
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    scrollbar = ttk.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def lakukan_pencarian():
        keyword = entry_cari.get()
        tree.delete(*tree.get_children())
        
        try:
            if keyword:
                cursor.execute('''
                    SELECT id, sample_name, temperature_40c, temperature_100c, vi_value, grade 
                    FROM samples 
                    WHERE sample_name LIKE ? 
                    ORDER BY id DESC
                ''', (f'%{keyword}%',))
            else:
                cursor.execute('''
                    SELECT id, sample_name, temperature_40c, temperature_100c, vi_value, grade 
                    FROM samples 
                    ORDER BY id DESC LIMIT 50
                ''')
            
            for row in cursor.fetchall():
                tree.insert('', tk.END, values=row)
                
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def pilih_data():
        global edit_mode, current_edit_id
        
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Pilih data terlebih dahulu!")
            return
        
        item = tree.item(selected[0])
        values = item['values']
        record_id = values[0]
        
        try:
            cursor.execute('''
                SELECT sample_name, temperature_40c, temperature_100c, vi_value, grade, notes 
                FROM samples WHERE id = ?
            ''', (record_id,))
            
            data = cursor.fetchone()
            if data:
                reset_form()
                
                entry_sample.insert(0, data[0])
                entry_v40.insert(0, str(data[1]))
                entry_v100.insert(0, str(data[2]))
                
                text_vi.config(state='normal')
                text_vi.insert(0, str(data[3]))
                text_vi.config(state='readonly')
                
                text_grade.config(state='normal')
                text_grade.insert(0, data[4])
                text_grade.config(state='readonly')
                
                entry_notes.insert(0, data[5] if data[5] else "")
                
                edit_mode = True
                current_edit_id = record_id
                label_id.config(text=f"✏️ Mode Edit - ID: {record_id}")
                
                hasil_temp['v40'] = data[1]
                hasil_temp['v100'] = data[2]
                hasil_temp['vi'] = data[3]
                hasil_temp['grade'] = data[4]
                
                win_cari.destroy()
                entry_v40.focus()
                
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def hapus_data_cari():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Pilih data yang akan dihapus!")
            return
        
        item = tree.item(selected[0])
        record_id = item['values'][0]
        sample_name = item['values'][1]
        
        if messagebox.askyesno("Konfirmasi", f"Hapus data '{sample_name}' (ID: {record_id})?"):
            try:
                cursor.execute("DELETE FROM samples WHERE id = ?", (record_id,))
                db.commit()
                tree.delete(selected[0])
                messagebox.showinfo("Sukses", "Data berhasil dihapus!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    frame_btn = tk.Frame(win_cari, pady=10)
    frame_btn.pack()
    
    tk.Button(frame_btn, text="🔍 Cari", command=lakukan_pencarian, font=('Arial', 10), width=12).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="✏️ Edit Pilihan", command=pilih_data, bg='lightgreen', font=('Arial', 10), width=14).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="🗑 Hapus Pilihan", command=hapus_data_cari, bg='salmon', font=('Arial', 10), width=14).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btn, text="Tutup", command=win_cari.destroy, font=('Arial', 10), width=12).pack(side=tk.LEFT, padx=5)
    
    lakukan_pencarian()
    tree.bind('<Double-1>', lambda e: pilih_data())

# ============================================
# FUNGSI MANAGE DATA
# ============================================

def hapus_dari_history():
    try:
        win = tk.Toplevel(window)
        win.title("History - Manage Data")
        win.geometry("750x450")
        
        cursor.execute('SELECT id, sample_name, temperature_40c, temperature_100c, vi_value, grade, notes FROM samples ORDER BY id DESC LIMIT 50')
        
        cols = ('ID', 'Sample', 'V40', 'V100', 'VI', 'Grade', 'Notes')
        tree = ttk.Treeview(win, columns=cols, show='headings', height=12)
        
        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        
        tree.heading('ID', text='ID')
        tree.column('ID', width=50)
        tree.heading('Sample', text='Sample Name')
        tree.column('Sample', width=180)
        tree.heading('V40', text='V40')
        tree.column('V40', width=70)
        tree.heading('V100', text='V100')
        tree.column('V100', width=70)
        tree.heading('VI', text='VI')
        tree.column('VI', width=60)
        tree.heading('Grade', text='Grade')
        tree.column('Grade', width=90)
        tree.heading('Notes', text='Notes')
        tree.column('Notes', width=180)
        
        for baris in cursor.fetchall():
            tree.insert('', tk.END, values=baris)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        btn_frame = tk.Frame(win)
        btn_frame.pack(pady=5)
        
        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Pilih data yang akan dihapus!")
                return
            
            item = tree.item(selected[0])
            values = item['values']
            record_id = values[0]
            sample_name = values[1]
            
            if messagebox.askyesno("Konfirmasi Hapus", f"Yakin hapus '{sample_name}' (ID: {record_id})?"):
                try:
                    cursor.execute("DELETE FROM samples WHERE id = ?", (record_id,))
                    db.commit()
                    tree.delete(selected[0])
                    messagebox.showinfo("Sukses", "Data berhasil dihapus!")
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        
        def edit_selected():
            global edit_mode, current_edit_id
            
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Pilih data yang akan diedit!")
                return
            
            item = tree.item(selected[0])
            values = item['values']
            record_id = values[0]
            
            try:
                cursor.execute('''
                    SELECT sample_name, temperature_40c, temperature_100c, vi_value, grade, notes 
                    FROM samples WHERE id = ?
                ''', (record_id,))
                
                data = cursor.fetchone()
                if data:
                    reset_form()
                    
                    entry_sample.insert(0, data[0])
                    entry_v40.insert(0, str(data[1]))
                    entry_v100.insert(0, str(data[2]))
                    
                    text_vi.config(state='normal')
                    text_vi.insert(0, str(data[3]))
                    text_vi.config(state='readonly')
                    
                    text_grade.config(state='normal')
                    text_grade.insert(0, data[4])
                    text_grade.config(state='readonly')
                    
                    entry_notes.insert(0, data[5] if data[5] else "")
                    
                    edit_mode = True
                    current_edit_id = record_id
                    label_id.config(text=f"\u270E Mode Edit - ID: {record_id}")
                    
                    hasil_temp['v40'] = data[1]
                    hasil_temp['v100'] = data[2]
                    hasil_temp['vi'] = data[3]
                    hasil_temp['grade'] = data[4]
                    
                    win.destroy()
                    entry_v40.focus()
                    
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        tk.Button(btn_frame, text="✏️ Edit Pilihan", command=edit_selected, bg='lightgreen', font=('Arial', 10), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🗑️ Hapus Pilihan", command=delete_selected, bg='salmon', font=('Arial', 10), width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Tutup", command=win.destroy, font=('Arial', 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tree.bind('<Double-1>', lambda e: edit_selected())
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ============================================
# FUNGSI HISTORY
# ============================================

def lihat_history():
    try:
        win = tk.Toplevel(window)
        win.title("History")
        win.geometry("550x350")
        
        cursor.execute('SELECT sample_name, vi_value, grade FROM samples ORDER BY id DESC LIMIT 20')
        
        cols = ('Sample', 'VI', 'Grade')
        tree = ttk.Treeview(win, columns=cols, show='headings', height=12)
        
        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        
        tree.heading('Sample', text='Sample Name')
        tree.heading('VI', text='VI')
        tree.heading('Grade', text='Grade')
        tree.column('Sample', width=280)
        tree.column('VI', width=80)
        tree.column('Grade', width=100)
        
        for baris in cursor.fetchall():
            tree.insert('', tk.END, values=baris)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ============================================
# FUNGSI ENTER
# ============================================

def enter_di_sample(event):
    entry_v40.focus()
    return "break"

def enter_di_v40(event):
    entry_v100.focus()
    return "break"

def enter_di_v100(event):
    hitung_vi()
    entry_notes.focus()
    return "break"

def enter_di_notes(event):
    simpan_ke_db()
    return "break"

# ============================================
# BINDING DAN TOMBOL
# ============================================

entry_sample.bind('<Return>', enter_di_sample)
entry_v40.bind('<Return>', enter_di_v40)
entry_v100.bind('<Return>', enter_di_v100)
entry_notes.bind('<Return>', enter_di_notes)

# Tombol utama dengan font lebih besar
FONT_BUTTON = ('Arial', 11, 'bold')

tk.Button(frame_tombol, text="HITUNG VI\n(Enter)", command=hitung_vi, bg='lightblue', 
          font=FONT_BUTTON, width=15, height=2).pack(pady=3)
tk.Button(frame_tombol, text="💾 SIMPAN\n(Enter)", command=simpan_ke_db, bg='lightgreen', 
          font=FONT_BUTTON, width=15, height=2).pack(pady=3)
tk.Button(frame_tombol, text="🔄 RESET", command=reset_form, 
          font=('Arial', 10), width=15).pack(pady=3)

# Frame fitur
frame_fitur = tk.Frame(window)
frame_fitur.pack(pady=10)

tk.Button(frame_fitur, text="🔍 CARI / EDIT", command=cari_data, bg='lightyellow', 
          font=('Arial', 10, 'bold'), width=16, height=2).pack(side=tk.LEFT, padx=5)
tk.Button(frame_fitur, text="📋 HISTORY", command=lihat_history, 
          font=('Arial', 10, 'bold'), width=16, height=2).pack(side=tk.LEFT, padx=5)
tk.Button(frame_fitur, text="🗂️ MANAGE", command=hapus_dari_history, bg='lightcoral', 
          font=('Arial', 10, 'bold'), width=16, height=2).pack(side=tk.LEFT, padx=5)

# ============================================
# STATUS BAR
# ============================================

status_label = tk.Label(window, 
         text=f"Database: TBL_VI.db | Standards: {len(data_standards)} baris", 
         font=('Arial', 10), relief=tk.SUNKEN, anchor=tk.W)
status_label.pack(fill=tk.X, side=tk.BOTTOM)

# ============================================
# JALANKAN
# ============================================

window.mainloop()
db.close()