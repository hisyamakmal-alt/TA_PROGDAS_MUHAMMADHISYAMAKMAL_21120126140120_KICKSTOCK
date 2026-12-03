import tkinter as tk
from tkinter import ttk, messagebox

# ==========================================
# 1. VARIABEL & TIPE DATA
# ==========================================
USERNAME = "admin"
PASSWORD = "futsal123"
MIN_GROSIR = 5        # minimal unit untuk diskon grosir
DISKON_GROSIR = 0.10  # diskon 10%

urutan_barang = 8     # nomor kode barang berikutnya (FTS-08)
urutan_nota = 1       # nomor nota penjualan berikutnya


# ==========================================
# 4. FUNCTION (Fungsi Utilitas & Perhitungan)
# ==========================================
def format_rupiah(nominal):
    """Mengubah angka menjadi format Rupiah."""
    return f"Rp {nominal:,.0f}".replace(",", ".")


def hitung_diskon(barang, jumlah):
    """Diskon 10% jika membeli minimal 5 unit, tetapi tidak boleh membuat rugi."""
    subtotal = barang.harga_jual * jumlah 
    modal = barang.harga_beli * jumlah
    # 2. PENGKONDISIAN
    if jumlah >= MIN_GROSIR:
        diskon = subtotal * DISKON_GROSIR
        # batasi diskon: harga setelah diskon minimal sama dengan modal
        diskon_maksimal = subtotal - modal
        return max(0, min(diskon, diskon_maksimal))
    return 0


def hitung_total_item(item):
    """Total bayar satu item keranjang = subtotal - diskon."""
    barang = item["barang"]
    jumlah = item["jumlah"]
    return barang.harga_jual * jumlah - hitung_diskon(barang, jumlah)


# ==========================================
# 5. OOP (Kelas Barang)
# ==========================================
class Barang:
    def __init__(self, kode, nama, kategori, harga_beli, harga_jual, stok):
        self.kode = kode
        self.nama = nama
        self.kategori = kategori
        self.harga_beli = harga_beli
        self.harga_jual = harga_jual
        self.stok = stok

    def tambah_stok(self, jumlah):
        self.stok += jumlah

    def kurangi_stok(self, jumlah):
        self.stok -= jumlah

    def label(self):
        """Teks untuk pilihan di dropdown."""
        return f"{self.kode} - {self.nama} (Stok: {self.stok})"


# ==========================================
# 1. ARRAY (List),Tuple dan Dictionary 
# ==========================================
daftar_barang = [
    Barang("FTS-01", "Sepatu Futsal Specs Lightspeed", "Sepatu", 750000, 800000, 10),
    Barang("FTS-02", "Sepatu Futsal Ortuseight Jogosala", "Sepatu", 600000, 750000, 10),
    Barang("FTS-03", "Kaus Kaki", "Aksesoris", 25000, 35000, 10),
    Barang("FTS-04", "Dekker", "Aksesoris", 30000, 40000, 10),
    Barang("FTS-05", "Bola Futsal Adidas Tango", "Bola", 350000, 500000, 10),
    Barang("FTS-06", "Jersey Futsal Adidas Condivo", "Apparel", 200000, 350000, 10),
    Barang("FTS-07", "Celana Pendek Futsal Nike", "Apparel", 75000, 100000, 10),
]
daftar_pembelian = []   # riwayat stok masuk (berisi tuple)
daftar_penjualan = []   # riwayat penjualan (berisi tuple)
keranjang = []          # isi keranjang: [{"barang": Barang, "jumlah": int}, ...]


# ==========================================
# FUNGSI BANTU GUI : Supaya kode tidak berulang
# ==========================================
def buat_input(parent, teks, isi=""):
    """Membuat label + kotak isian, lalu mengembalikan kotak isiannya."""
    tk.Label(parent, text=teks).pack(anchor="w")
    entry = tk.Entry(parent, width=28)
    entry.insert(0, isi)
    entry.pack(fill="x", pady=(2, 8))
    return entry


def buat_combo(parent, teks):
    tk.Label(parent, text=teks).pack(anchor="w")
    combo = ttk.Combobox(parent, state="readonly", width=28)
    combo.pack(fill="x", pady=(2, 8))
    return combo


def buat_tabel(parent, kolom, lebar, tinggi=10):
    tabel = ttk.Treeview(parent, columns=kolom, show="headings", height=tinggi)
    # 3. PERULANGAN (for)
    for nama_kolom, lebar_kolom in zip(kolom, lebar):
        tabel.heading(nama_kolom, text=nama_kolom)
        tabel.column(nama_kolom, width=lebar_kolom, anchor="center")
    tabel.pack(fill="both", expand=True)
    return tabel


def isi_combo(combo, opsi):
    """Mengisi dropdown, pilihan yang sedang aktif dipertahankan."""
    idx = combo.current()
    combo["values"] = opsi
    if len(opsi) == 0:
        combo.set("")
    elif 0 <= idx < len(opsi):
        combo.current(idx)
    else:
        combo.current(0)


def baca_jumlah(entry):
    """Membaca jumlah dari entry. Return None jika tidak valid."""
    try:
        jumlah = int(entry.get())
    except ValueError:
        messagebox.showwarning("Peringatan", "Jumlah harus berupa angka bulat.")
        return None
    if jumlah <= 0:
        messagebox.showwarning("Peringatan", "Jumlah minimal 1.")
        return None
    return jumlah


# ==========================================
# LOGIKA: DATA BARANG
# ==========================================
def tambah_barang():
    global urutan_barang
    nama = e_nama.get().strip()
    if nama == "":
        messagebox.showwarning("Peringatan", "Nama barang wajib diisi.")
        return
    try:
        harga_beli = float(e_hbeli.get())
        harga_jual = float(e_hjual.get())
        stok = int(e_stok.get())
    except ValueError:
        messagebox.showwarning("Peringatan", "Harga dan stok harus berupa angka.")
        return
    if harga_beli <= 0 or harga_jual <= 0 or stok < 0:
        messagebox.showwarning("Peringatan", "Harga harus lebih dari 0 dan stok tidak boleh negatif.")
        return

    # 2. PENGKONDISIAN: harga beli tidak boleh lebih mahal dari harga jual
    if harga_beli > harga_jual:
        messagebox.showwarning(
            "Peringatan",
            f"Harga beli ({format_rupiah(harga_beli)}) tidak boleh lebih mahal "
            f"dari harga jual ({format_rupiah(harga_jual)})."
        )
        return

    kode = f"FTS-{urutan_barang:02d}"
    urutan_barang += 1
    daftar_barang.append(Barang(kode, nama, c_kategori.get(), harga_beli, harga_jual, stok))

    e_nama.delete(0, tk.END)
    e_hbeli.delete(0, tk.END)
    e_hjual.delete(0, tk.END)
    refresh_semua()

def hapus_barang():
    pilih = tree_barang.selection()
    if not pilih:
        messagebox.showinfo("Info", "Pilih barang yang ingin dihapus.")
        return
    posisi = tree_barang.index(pilih[0])
    barang = daftar_barang[posisi]
    if messagebox.askyesno("Konfirmasi", f"Hapus '{barang.nama}'?"):
        # hapus juga dari keranjang jika ada
        for item in keranjang[:]:
            if item["barang"] is barang:
                keranjang.remove(item)
        daftar_barang.remove(barang)
        refresh_semua()


# ==========================================
# LOGIKA: PEMBELIAN (STOK MASUK)
# ==========================================
def tambah_pembelian():
    idx = combo_beli.current()
    supplier = e_supplier.get().strip()
    if idx < 0 or supplier == "":
        messagebox.showwarning("Peringatan", "Supplier dan barang wajib diisi.")
        return
    jumlah = baca_jumlah(e_jml_beli)
    if jumlah is None:
        return

    barang = daftar_barang[idx]
    barang.tambah_stok(jumlah)
    total = barang.harga_beli * jumlah
    kode = f"BLI-{len(daftar_pembelian) + 1:03d}"
    daftar_pembelian.append(
        (kode, supplier, barang.nama, jumlah, format_rupiah(barang.harga_beli), format_rupiah(total))
    )
    refresh_semua()
    messagebox.showinfo("Berhasil", f"Stok '{barang.nama}' bertambah {jumlah} unit.")


# ==========================================
# LOGIKA: KASIR + KERANJANG
# ==========================================
def tambah_ke_keranjang():
    idx = combo_jual.current()
    if idx < 0:
        messagebox.showwarning("Peringatan", "Pilih barang dulu.")
        return
    jumlah = baca_jumlah(e_jml_jual)
    if jumlah is None:
        return

    barang = daftar_barang[idx]

    # cek apakah barang ini sudah ada di keranjang
    sudah_ada = None
    for item in keranjang:
        if item["barang"] is barang:
            sudah_ada = item

    jumlah_di_keranjang = 0
    if sudah_ada is not None:
        jumlah_di_keranjang = sudah_ada["jumlah"]

    # cek stok
    if jumlah_di_keranjang + jumlah > barang.stok:
        messagebox.showwarning(
            "Stok Tidak Cukup",
            f"Sisa stok {barang.stok} unit, sudah di keranjang {jumlah_di_keranjang} unit.",
        )
        return

    if sudah_ada is not None:
        sudah_ada["jumlah"] += jumlah
    else:
        keranjang.append({"barang": barang, "jumlah": jumlah})
    refresh_semua()


def hapus_dari_keranjang():
    pilih = tree_keranjang.selection()
    if not pilih:
        messagebox.showinfo("Info", "Pilih item keranjang yang ingin dihapus.")
        return
    posisi = tree_keranjang.index(pilih[0])
    del keranjang[posisi]
    refresh_semua()


def bayar():
    global urutan_nota
    pembeli = e_pembeli.get().strip()
    if pembeli == "":
        messagebox.showwarning("Peringatan", "Nama pembeli wajib diisi.")
        return
    if len(keranjang) == 0:
        messagebox.showwarning("Peringatan", "Keranjang masih kosong.")
        return

    nota = f"JWL-{urutan_nota:03d}"
    urutan_nota += 1
    total_bayar = 0

    # 3. PERULANGAN (for): proses setiap item di keranjang
    for item in keranjang:
        barang = item["barang"]
        jumlah = item["jumlah"]
        total = hitung_total_item(item)
        barang.kurangi_stok(jumlah)
        daftar_penjualan.append(
            (nota, pembeli, barang.nama, jumlah, format_rupiah(barang.harga_jual), format_rupiah(total))
        )
        total_bayar += total

    keranjang.clear()
    e_pembeli.delete(0, tk.END)
    refresh_semua()
    messagebox.showinfo("Pembayaran Berhasil", f"No. Nota: {nota}\nTotal Bayar: {format_rupiah(total_bayar)}")


# ==========================================
# REFRESH TAMPILAN GUI
# ==========================================
def refresh_semua():
    # tabel barang
    tree_barang.delete(*tree_barang.get_children())
    for b in daftar_barang:
        tree_barang.insert("", "end", values=(
            b.kode, b.nama, b.kategori, format_rupiah(b.harga_beli), format_rupiah(b.harga_jual), b.stok))

    # dropdown barang (tab pembelian & kasir)
    opsi = [b.label() for b in daftar_barang]
    isi_combo(combo_beli, opsi)
    isi_combo(combo_jual, opsi)

    # riwayat pembelian
    tree_beli.delete(*tree_beli.get_children())
    for baris in daftar_pembelian:
        tree_beli.insert("", "end", values=baris)

    # riwayat penjualan
    tree_jual.delete(*tree_jual.get_children())
    for baris in daftar_penjualan:
        tree_jual.insert("", "end", values=baris)

    # keranjang + total
    tree_keranjang.delete(*tree_keranjang.get_children())
    total = 0
    for item in keranjang:
        b = item["barang"]
        jumlah = item["jumlah"]
        subtotal = hitung_total_item(item)
        tree_keranjang.insert("", "end", values=(
            b.nama, jumlah, format_rupiah(b.harga_jual), format_rupiah(hitung_diskon(b, jumlah)),
            format_rupiah(subtotal)))
        total += subtotal
    label_total.config(text=f"Total Bayar: {format_rupiah(total)}")


# ==========================================
# 6. GUI - TAB-TAB
# ==========================================
def buat_tab_barang(tab):
    global e_nama, c_kategori, e_hbeli, e_hjual, e_stok, tree_barang

    form = tk.LabelFrame(tab, text="Tambah Barang", padx=10, pady=10)
    form.pack(side="left", fill="y", padx=5, pady=5)

    e_nama = buat_input(form, "Nama Barang")
    tk.Label(form, text="Kategori").pack(anchor="w")
    c_kategori = ttk.Combobox(form, values=["Sepatu", "Bola", "Apparel", "Aksesoris"], state="readonly")
    c_kategori.current(0)
    c_kategori.pack(fill="x", pady=(2, 8))
    e_hbeli = buat_input(form, "Harga Beli (Rp)")
    e_hjual = buat_input(form, "Harga Jual (Rp)")
    e_stok = buat_input(form, "Stok Awal", "10")

    tk.Button(form, text="+ Tambah Barang", bg="#0284C7", fg="white", command=tambah_barang).pack(fill="x", pady=3)
    tk.Button(form, text="Hapus Barang Terpilih", bg="#DC2626", fg="white", command=hapus_barang).pack(fill="x", pady=3)

    kanan = tk.LabelFrame(tab, text="Daftar Barang", padx=10, pady=10)
    kanan.pack(side="right", fill="both", expand=True, padx=5, pady=5)
    tree_barang = buat_tabel(
        kanan,
        ("Kode", "Nama", "Kategori", "Harga Beli", "Harga Jual", "Stok"),
        (70, 230, 90, 110, 110, 60),
        tinggi=18,
    )


def buat_tab_pembelian(tab):
    global e_supplier, combo_beli, e_jml_beli, tree_beli

    form = tk.LabelFrame(tab, text="Input Pembelian Stok", padx=10, pady=10)
    form.pack(side="left", fill="y", padx=5, pady=5)

    e_supplier = buat_input(form, "Nama Supplier", "CV Sportindo Jaya")
    combo_beli = buat_combo(form, "Pilih Barang")
    e_jml_beli = buat_input(form, "Jumlah Beli (Unit)", "5")
    tk.Button(form, text="+ Simpan Pembelian", bg="#D97706", fg="white", command=tambah_pembelian).pack(fill="x", pady=3)

    kanan = tk.LabelFrame(tab, text="Riwayat Pembelian", padx=10, pady=10)
    kanan.pack(side="right", fill="both", expand=True, padx=5, pady=5)
    tree_beli = buat_tabel(
        kanan,
        ("No. Beli", "Supplier", "Barang", "Jumlah", "Harga Beli", "Total"),
        (80, 150, 220, 60, 110, 110),
        tinggi=18,
    )


def buat_tab_kasir(tab):
    global e_pembeli, combo_jual, e_jml_jual, tree_keranjang, label_total, tree_jual

    form = tk.LabelFrame(tab, text="Kasir", padx=10, pady=10)
    form.pack(side="left", fill="y", padx=5, pady=5)

    e_pembeli = buat_input(form, "Nama Pembeli / Tim")
    combo_jual = buat_combo(form, "Pilih Barang")
    e_jml_jual = buat_input(form, "Jumlah (Unit)", "1")
    tk.Button(form, text="+ Masukkan ke Keranjang", bg="#0284C7", fg="white",
              command=tambah_ke_keranjang).pack(fill="x", pady=3)
    tk.Label(form, text=f"Diskon {int(DISKON_GROSIR * 100)}% untuk pembelian\nminimal {MIN_GROSIR} unit per barang",
             fg="#64748B", justify="left").pack(anchor="w", pady=(10, 0))

    kanan = tk.Frame(tab)
    kanan.pack(side="right", fill="both", expand=True, padx=5, pady=5)

    # keranjang
    kotak_keranjang = tk.LabelFrame(kanan, text="Keranjang", padx=10, pady=10)
    kotak_keranjang.pack(fill="both", expand=True)
    tree_keranjang = buat_tabel(
        kotak_keranjang,
        ("Barang", "Jumlah", "Harga", "Diskon", "Subtotal"),
        (230, 60, 110, 100, 120),
        tinggi=6,
    )
    bawah = tk.Frame(kotak_keranjang)
    bawah.pack(fill="x", pady=(8, 0))
    label_total = tk.Label(bawah, text="Total Bayar: Rp 0", font=("Arial", 12, "bold"))
    label_total.pack(side="left")
    tk.Button(bawah, text="Bayar", bg="#059669", fg="white", command=bayar).pack(side="right")
    tk.Button(bawah, text="Hapus Item", bg="#DC2626", fg="white", command=hapus_dari_keranjang).pack(side="right", padx=5)

    # riwayat penjualan
    kotak_riwayat = tk.LabelFrame(kanan, text="Riwayat Penjualan", padx=10, pady=10)
    kotak_riwayat.pack(fill="both", expand=True, pady=(8, 0))
    tree_jual = buat_tabel(
        kotak_riwayat,
        ("No. Nota", "Pembeli", "Barang", "Jumlah", "Harga", "Total"),
        (80, 130, 200, 60, 100, 110),
        tinggi=6,
    )


# ==========================================
# 6. GUI - LOGIN & JENDELA UTAMA
# ==========================================
def buka_toko():
    root.title("KickStock : Sistem Inventaris, Pembelian & Kasir")
    root.geometry("1000x620")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    tab1 = tk.Frame(notebook)
    tab2 = tk.Frame(notebook)
    tab3 = tk.Frame(notebook)
    notebook.add(tab1, text="  1. Data Barang  ")
    notebook.add(tab2, text="  2. Pembelian (Stok Masuk)  ")
    notebook.add(tab3, text="  3. Kasir (Penjualan)  ")

    buat_tab_barang(tab1)
    buat_tab_pembelian(tab2)
    buat_tab_kasir(tab3)
    refresh_semua()


def proses_login():
    # 2. PENGKONDISIAN
    if entry_user.get().strip() == USERNAME and entry_pass.get().strip() == PASSWORD:
        for widget in root.winfo_children():
            widget.destroy()
        buka_toko()
    else:
        messagebox.showerror("Login Gagal", "Username atau password salah!")


def tampil_login():
    global entry_user, entry_pass
    root.title("Login Admin - KickStock")
    root.geometry("320x230")

    tk.Label(root, text="KickStock", font=("Arial", 18, "bold"), fg="#0284C7").pack(pady=(15, 0))
    tk.Label(root, text="Toko Perlengkapan Futsal").pack(pady=(0, 10))

    tk.Label(root, text="Username").pack()
    entry_user = tk.Entry(root)
    entry_user.pack()
    tk.Label(root, text="Password").pack()
    entry_pass = tk.Entry(root, show="*")
    entry_pass.pack()
    entry_pass.bind("<Return>", lambda event: proses_login())

    tk.Button(root, text="Masuk", bg="#0284C7", fg="white", width=15, command=proses_login).pack(pady=12)


# ==========================================
# PROGRAM UTAMA
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    tampil_login()
    root.mainloop()