import tkinter as Tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "inventori_5c"
}

class AplikasiInv:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Inventori Barang Kelas 5C")
        self.root.geometry("1000x650")
        self.root.resizable(False, False)

        # Inisialisasi database
        self.db_name = DB_CONFIG["database"]
        self.conn = None
        self.cursor = None

        self.connect_database()
        self.create_tables()

        # Frame utama
        self.main_frame = Tk.Frame(self.root, bg="#FFD1DC")
        self.main_frame.pack(fill="both", expand=True)

        # Menubar
        menubar = Tk.Menu(self.root)

        menu_databarang = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Data Barang", menu=menu_databarang)
        menu_databarang.add_command(label="Input Data Barang", command=self.form_input_brg)
        menu_databarang.add_command(label="Daftar Barang", command=self.daftar_barang)

        menu_stock = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Stock", menu=menu_stock)
        menu_stock.add_command(label="Cek Stock", command=self.halaman_stock)

        menu_harga = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Harga", menu=menu_harga)
        menu_harga.add_command(label="Set Harga Jual", command=self.halaman_harga)
        menu_harga.add_command(label="Laporan Harga", command=self.laporan_harga)

        menu_jual = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Penjualan", menu=menu_jual)
        menu_jual.add_command(label="Transaksi Jual", command=self.halaman_jual)
        menu_jual.add_command(label="Laporan Penjualan", command=self.laporan_penjualan)
        menu_jual.add_command(label="Detail Jual", command=self.laporan_detail_jual)
        self.cart_items = []     # Dictionary untuk cart system pada penjualan

        menu_beli = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Pembelian", menu=menu_beli)
        menu_beli.add_command(label="Transaksi Beli", command=self.halaman_beli)
        menu_beli.add_command(label="Laporan Pembelian", command=self.laporan_pembelian)
        menu_beli.add_command(label="Detail Beli", command=self.laporan_detail_beli)

        menu_exit = Tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Exit", menu=menu_exit)
        menu_exit.add_command(label="Quit", command=self.root.quit)

        self.root.config(menu=menubar)

        # Melihat view_welcome sebagai halaman pertama
        self.view_welcome()

    # Fungsi untuk database
    def connect_database(self):
        try:
            # Konek ke database inventori_5c, jika tidak ada, maka dibuat
            tmp = mysql.connector.connect(host=DB_CONFIG["host"],
                                          user=DB_CONFIG["user"],
                                          password=DB_CONFIG["password"])
            tmp_cursor = tmp.cursor()
            tmp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_name}")
            tmp.commit()
            tmp_cursor.close()
            tmp.close()

            self.conn = mysql.connector.connect(host=DB_CONFIG["host"],
                                                user=DB_CONFIG["user"],
                                                password=DB_CONFIG["password"],
                                                database=self.db_name)
            self.cursor = self.conn.cursor(buffered=True)
        except Error as e:
            messagebox.showerror("Database Error", f"Gagal konek ke MySQL:\n{e}")
            self.root.destroy()

    # Fungsi untuk tabel pada database, jika tidak ada, maka dibuat
    def create_tables(self):
        queries = [
            # data_barang
            """
            CREATE TABLE IF NOT EXISTS data_barang (
                idbarang INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(50) UNIQUE,
                nama VARCHAR(200),
                satuan VARCHAR(50),
                aktif TINYINT DEFAULT 1,
                hapus TINYINT DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """,
            # stock
            """
            CREATE TABLE IF NOT EXISTS stock (
                idstock INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(50),
                jumlah INT DEFAULT 0,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                CONSTRAINT fk_stock_kode FOREIGN KEY (kode) REFERENCES data_barang(kode) ON DELETE CASCADE
            )
            """,
            # harga
            """
            CREATE TABLE IF NOT EXISTS harga (
                idharga INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(50),
                harga_beli INT DEFAULT 0,
                harga_jual INT DEFAULT 0,
                CONSTRAINT fk_harga_kode FOREIGN KEY (kode) REFERENCES data_barang(kode) ON DELETE CASCADE
            )
            """,
            # pembelian (master)
            """
            CREATE TABLE IF NOT EXISTS pembelian (
                idbeli INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(100),
                tanggal DATETIME DEFAULT CURRENT_TIMESTAMP,
                grand_total_beli INT DEFAULT 0
            )
            """,
            # detail_beli
            """
            CREATE TABLE IF NOT EXISTS detail_beli (
                iddetailbeli INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(100),
                kode VARCHAR(50),
                jumlah INT,
                harga_beli INT,
                total_harga INT
            )
            """,
            # penjualan (master)
            """
            CREATE TABLE IF NOT EXISTS penjualan (
                idjual INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(100),
                tanggal DATETIME DEFAULT CURRENT_TIMESTAMP,
                grand_total_jual INT DEFAULT 0
            )
            """,
            # detail_jual
            """
            CREATE TABLE IF NOT EXISTS detail_jual (
                iddetailjual INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(100),
                kode VARCHAR(50),
                jumlah INT,
                harga_jual INT,
                total_harga INT
            )
            """
        ]

        try:
            for q in queries:
                self.cursor.execute(q)
            self.conn.commit()
        except Error as e:
            messagebox.showerror("Error", f"Gagal membuat tabel:\n{e}")

    # UI
    def clear_frame(self):
        for w in self.main_frame.winfo_children():
            w.destroy()

    def view_welcome(self):
        self.clear_frame()
        lbl = Tk.Label(self.main_frame, text="Selamat Datang di Aplikasi Inventory",
                       font=("Book Antiqua", 28, "bold"), bg="#FFD1DC", fg="white")
        lbl.pack(expand=True)

    # Form input data barang
    def form_input_brg(self):
        self.clear_frame()
        Tk.Label(self.main_frame, text="Form Input Data Barang",
                 font=("Book Antiqua", 22, "bold"), bg="#FFD1DC", fg="white").pack(pady=14)

        frame = Tk.Frame(self.main_frame, bg="#FFCCE5", bd=2, relief="groove")
        frame.pack(pady=10, ipadx=10, ipady=10)

        self.var_kode = Tk.StringVar()
        self.var_nama = Tk.StringVar()
        self.var_satuan = Tk.StringVar()

        Tk.Label(frame, text="Kode Barang").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        self.ent_kode = Tk.Entry(frame, width=30, textvariable=self.var_kode)
        self.ent_kode.grid(row=0, column=1, padx=6, pady=6)

        Tk.Label(frame, text="Nama Barang").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        self.ent_nama = Tk.Entry(frame, width=30, textvariable=self.var_nama)
        self.ent_nama.grid(row=1, column=1, padx=6, pady=6)

        Tk.Label(frame, text="Satuan").grid(row=2, column=0, padx=6, pady=6, sticky="w")
        self.ent_satuan = Tk.Entry(frame, width=30, textvariable=self.var_satuan)
        self.ent_satuan.grid(row=2, column=1, padx=6, pady=6)

        btn_frame = Tk.Frame(frame, bg="#FFCCE5")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=12)

        Tk.Button(btn_frame, text="Simpan Data", width=14, bg="blue", fg="white",
                  command=self.save_data_barang).pack(side="left", padx=8)
        Tk.Button(btn_frame, text="Kembali", width=14, bg="red", fg="white",
                  command=self.view_welcome).pack(side="left", padx=8)

    # Fungsi input data barang
    def save_data_barang(self):
        kode = self.var_kode.get().strip()
        nama = self.var_nama.get().strip()
        satuan = self.var_satuan.get().strip()

        if not kode or not nama:
            messagebox.showwarning("Validation", "Kode dan Nama wajib diisi.")
            return

        try:
            # Check jika kode barang sudah ada
            self.cursor.execute("SELECT kode FROM data_barang WHERE kode = %s", (kode,))
            existing = self.cursor.fetchone()

            # Jika ada, tidak usah dibuat
            if existing:
                messagebox.showwarning("Duplikasi", f"Kode barang '{kode}' sudah ada!")
                return 

            # Jika tidak ada, insert
            self.cursor.execute(
                "INSERT INTO data_barang (kode, nama, satuan, aktif) VALUES (%s, %s, %s, %s)",
                (kode, nama, satuan, 0)
            )
            self.cursor.execute(
                "INSERT INTO stock (kode, jumlah) VALUES (%s, %s)",
                (kode, 0)
            )
            self.cursor.execute(
                "INSERT INTO harga (kode, harga_beli, harga_jual) VALUES (%s, %s, %s)",
                (kode, 0, 0)
            )

            self.conn.commit()
            messagebox.showinfo("Sukses", "Data barang disimpan.")
            self.form_input_brg() 

        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Gagal menyimpan data: {e}")


    # Frame daftar barang
    def daftar_barang(self):
        self.clear_frame()
        Tk.Label(self.main_frame, text="Daftar Barang",
                 font=("Book Antiqua", 20, "bold"), bg="#FFD1DC", fg="white").pack(pady=10)

        container = Tk.Frame(self.main_frame)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("kode", "nama", "satuan", "stok", "harga_beli", "harga_jual", "status")
        tree = ttk.Treeview(container, columns=cols, show="headings", height=18)
        tree.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        vsb.pack(side="left", fill="y")
        tree.configure(yscroll=vsb.set)

        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, anchor="w", width=130)

        # Query daftar barang
        query = """
            SELECT d.kode, d.nama, d.satuan,
                   IFNULL(s.jumlah,0) AS stok,
                   IFNULL(h.harga_beli,0) AS harga_beli,
                   IFNULL(h.harga_jual,0) AS harga_jual,
                   d.aktif
            FROM data_barang d
            LEFT JOIN stock s ON d.kode = s.kode
            LEFT JOIN harga h ON d.kode = h.kode
            WHERE d.hapus = 0
            ORDER BY d.nama
        """
        try:
            self.cursor.execute(query)
            for row in self.cursor.fetchall():
                tree.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error", f"Gagal membaca data:\n{e}")

    # Frame cek stock
    def halaman_stock(self):
        self.clear_frame()
        Tk.Label(self.main_frame, text="Cek Stock",
                 font=("Book Antiqua", 20, "bold"), bg="#FFD1DC", fg="white").pack(pady=10)

        f = Tk.Frame(self.main_frame, bg="#FFD1DC")
        f.pack(pady=6)

        Tk.Label(f, text="Masukkan Kode Barang:").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        self.var_cek_kode = Tk.StringVar()
        Tk.Entry(f, textvariable=self.var_cek_kode, width=30).grid(row=0, column=1, padx=6, pady=6)

        Tk.Button(f, text="Cek", command=self.cek_stok, width=12).grid(row=0, column=2, padx=6)

        cols = ("kode", "nama", "stok", "satuan")
        tree = ttk.Treeview(self.main_frame, columns=cols, show="headings", height=14)
        tree.pack(pady=8, padx=10, fill="both", expand=True)
        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, width=200, anchor="w")

        try:
            self.cursor.execute("""
                SELECT d.kode, d.nama, IFNULL(s.jumlah,0) AS stok, d.satuan
                FROM data_barang d
                LEFT JOIN stock s ON d.kode = s.kode
                WHERE d.hapus = 0
                ORDER BY d.nama
            """)
            for r in self.cursor.fetchall():
                tree.insert("", "end", values=r)
        except Error as e:
            messagebox.showerror("Error", f"Gagal mengambil stock:\n{e}")

    # Fungsi cek stok
    def cek_stok(self):
        kode = self.var_cek_kode.get().strip()
        if not kode:
            messagebox.showwarning("Validation", "Masukkan kode barang.")
            return
        try:
            self.cursor.execute("SELECT d.nama, IFNULL(s.jumlah,0), d.satuan FROM data_barang d LEFT JOIN stock s ON d.kode=s.kode WHERE d.kode=%s", (kode,))
            res = self.cursor.fetchone()
            if res:
                nama, jumlah, satuan = res
                messagebox.showinfo("Stok", f"{kode} - {nama}\nStok: {jumlah}\nSatuan: {satuan}")
            else:
                messagebox.showerror("Not Found", "Barang tidak ditemukan.")
        except Error as e:
            messagebox.showerror("Error", f"Gagal mengecek stok:\n{e}")

    # Frame harga
    def halaman_harga(self):
        self.clear_frame()
        Tk.Label(self.main_frame, text="Set Harga Jual/Beli",
                 font=("Book Antiqua", 20, "bold"), bg="#FFD1DC", fg="white").pack(pady=10)

        frame = Tk.Frame(self.main_frame, bg="#FFD1DC")
        frame.pack(pady=8)

        Tk.Label(frame, text="Kode Barang").grid(row=0, column=0, padx=6, pady=6)
        self.var_harga_kode = Tk.StringVar()
        Tk.Entry(frame, textvariable=self.var_harga_kode, width=30).grid(row=0, column=1, padx=6, pady=6)

        Tk.Label(frame, text="Harga Beli").grid(row=1, column=0, padx=6, pady=6)
        self.var_harga_beli = Tk.StringVar()
        Tk.Entry(frame, textvariable=self.var_harga_beli, width=30).grid(row=1, column=1, padx=6, pady=6)

        Tk.Label(frame, text="Harga Jual").grid(row=2, column=0, padx=6, pady=6)
        self.var_harga_jual = Tk.StringVar()
        Tk.Entry(frame, textvariable=self.var_harga_jual, width=30).grid(row=2, column=1, padx=6, pady=6)

        btnf = Tk.Frame(frame, bg="#FFD1DC")
        btnf.grid(row=3, column=0, columnspan=2, pady=10)
        Tk.Button(btnf, text="Set Harga", command=self.set_harga_jual, width=14).pack(side="left", padx=6)
        Tk.Button(btnf, text="Kembali", command=self.view_welcome, width=14).pack(side="left", padx=6)

    # Fungsi untuk input harga jual
    def set_harga_jual(self):
        kode = self.var_harga_kode.get().strip()
        try:
            harga_beli = int(self.var_harga_beli.get() or 0)
            harga_jual = int(self.var_harga_jual.get() or 0)
        except ValueError:
            messagebox.showwarning("Validation", "Harga harus berupa angka.")
            return

        if not kode:
            messagebox.showwarning("Validation", "Masukkan kode barang.")
            return

        # Check jika kode tersebut ada
        self.cursor.execute("SELECT idbarang FROM data_barang WHERE kode=%s", (kode,))
        if not self.cursor.fetchone():
            messagebox.showerror("Error", "Kode barang tidak ditemukan dalam data barang.")
            return

        try:
            # Check jika row harga dengan kode tersebut sudah ada, jika ada, update saja
            self.cursor.execute("SELECT idharga FROM harga WHERE kode=%s", (kode,))
            if self.cursor.fetchone():
                self.cursor.execute(
                    "UPDATE harga SET harga_beli=%s, harga_jual=%s WHERE kode=%s",
                    (harga_beli, harga_jual, kode)
                )
            else:
                self.cursor.execute(
                    "INSERT INTO harga (kode, harga_beli, harga_jual) VALUES (%s,%s,%s)",
                    (kode, harga_beli, harga_jual)
                )

            self.conn.commit()
            messagebox.showinfo("Sukses", "Harga berhasil disimpan.")

        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Gagal menyimpan harga:\n{e}")

    # Frame transaksi penjualan
    def halaman_jual(self):
        self.clear_frame()
        self.cart_items = []

        Tk.Label(self.main_frame, text="Transaksi Penjualan",
                font=("Book Antiqua", 20, "bold"), bg="#FFD1DC", fg="white").pack(pady=10)

        form = Tk.Frame(self.main_frame, bg="#FFCCE5", bd=2, relief="groove")
        form.pack(pady=10)

        self.var_jual_kode = Tk.StringVar()
        self.var_jual_qty = Tk.StringVar()

        Tk.Label(form, text="Kode").grid(row=0, column=0, padx=5, pady=5)
        Tk.Entry(form, textvariable=self.var_jual_kode, width=20).grid(row=0, column=1)

        Tk.Label(form, text="Jumlah").grid(row=1, column=0, padx=5, pady=5)
        Tk.Entry(form, textvariable=self.var_jual_qty, width=20).grid(row=1, column=1)

        Tk.Button(form, text="Tambah Item", bg="green", fg="white",
                command=self.add_item_to_cart).grid(row=2, columnspan=2, pady=10)

        self.tree = ttk.Treeview(self.main_frame, columns=("kode","nama","qty","harga","total"),
                                show="headings", height=8)
        self.tree.pack(pady=10)

        for c in ("kode","nama","qty","harga","total"):
            self.tree.heading(c, text=c.upper())

        self.label_grand_total = Tk.Label(self.main_frame,
                                        text="Grand Total: 0",
                                        font=("Book Antiqua", 14, "bold"),
                                        bg="#FFD1DC")
        self.label_grand_total.pack(pady=5)

        Tk.Button(self.main_frame, text="Proses Penjualan", bg="blue", fg="white",
                command=self.proses_penjualan).pack(pady=10)

        Tk.Button(self.main_frame, text="Kembali", bg="red", fg="white",
                command=self.view_welcome).pack()

    def add_item_to_cart(self):
        kode = self.var_jual_kode.get().strip()

        # Validasi
        try:
            qty_input = int(self.var_jual_qty.get())
        except ValueError:
            messagebox.showwarning("Validation", "Jumlah harus angka.")
            return

        if not kode:
            messagebox.showwarning("Validation", "Masukkan kode barang.")
            return
        if qty_input <= 0:
            messagebox.showwarning("Validation", "Jumlah harus > 0.")
            return

        # Ambil stok saat ini dari DB
        try:
            self.cursor.execute("SELECT IFNULL(jumlah,0) FROM stock WHERE kode=%s", (kode,))
            r = self.cursor.fetchone()
        except Error as e:
            messagebox.showerror("Error", f"Gagal mengecek stok:\n{e}")
            return

        if not r:
            messagebox.showwarning("Validation", "Barang tidak ditemukan (stock).")
            return

        stok_db = int(r[0])

        # Jika pembelian melebihi stok tersedia -> tolak
        if qty_input > stok_db:
            messagebox.showwarning("Validation", f"Stok tidak cukup.\nStok tersedia: {stok_db}")
            return

        # Ambil nama & harga_jual
        try:
            self.cursor.execute("SELECT nama FROM data_barang WHERE kode=%s", (kode,))
            r = self.cursor.fetchone()
            if not r:
                messagebox.showerror("Error", "Kode barang tidak ditemukan (data_barang).")
                return
            nama = r[0]

            self.cursor.execute("SELECT IFNULL(harga_jual,0) FROM harga WHERE kode=%s", (kode,))
            hr = self.cursor.fetchone()
            harga = int(hr[0]) if hr else 0
        except Error as e:
            messagebox.showerror("Error", f"Gagal mengambil data barang/harga:\n{e}")
            return

        # Jika sudah ada di cart, update qty
        for idx, item in enumerate(self.cart_items):
            if str(item["kode"]) == str(kode):
                # tambahkan qty
                new_qty = qty_input
                new_total = new_qty * harga
                self.cart_items[idx]["qty"] = new_qty
                self.cart_items[idx]["total"] = new_total
                self.cart_items[idx]["harga"] = harga
                break
        else:
            # jika belum ada, append
            total = qty_input * harga
            self.cart_items.append({"kode": kode, "nama": nama, "qty": qty_input, "harga": harga, "total": total})

        # refresh tampilan tree dari cart_items
        self.refresh_cart_view()

        # bersihkan input
        self.var_jual_kode.set("")
        self.var_jual_qty.set("")

    def refresh_cart_view(self):
        # clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # refill tree
        for it in self.cart_items:
            self.tree.insert("", "end",
                            values=(it["kode"], it["nama"], it["qty"], it["harga"], it["total"]))

        grand = self.get_grand_total()
        self.label_grand_total.config(text=f"Grand Total: {grand}")

    # Fungsi menghitung grand total
    def get_grand_total(self):
        grand = 0
        for it in self.cart_items:
            grand += int(it["total"])
        return grand

    # Fungsi cart di kosongkan
    def _clear_cart(self):
        if not self.cart_items:
            return
        if not messagebox.askyesno("Konfirmasi", "Kosongkan cart?"):
            return

        self.cart_items = []
        self.refresh_cart_view()
        self.label_grand_total.config(text="Grand Total: 0")

    def proses_penjualan(self):
        if not self.cart_items:
            messagebox.showwarning("Validation", "Tidak ada barang dalam transaksi.")
            return

        # Hitung grand total
        grand_total = self.get_grand_total()
        nota = f"NOTA-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        try:
            # Mulai transaksi DB
            # Insert master penjualan
            self.cursor.execute("INSERT INTO penjualan (nota, grand_total_jual) VALUES (%s,%s)", (nota, grand_total))
            # Insert detail dan update stok per item
            for it in self.cart_items:
                kode = it["kode"]
                qty = int(it["qty"])
                total = int(it["total"])

                # Insert detail
                self.cursor.execute(
                    "INSERT INTO detail_jual (nota, kode, jumlah, total_harga) VALUES (%s,%s,%s,%s)",
                    (nota, kode, qty, total)
                )

                # Kurangi stok
                self.cursor.execute("UPDATE stock SET jumlah = jumlah - %s WHERE kode=%s", (qty, kode))

                self.cursor.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                sisa_stock = self.cursor.fetchone()[0]

                if sisa_stock <= 0:
                    self.cursor.execute(
                        "UPDATE data_barang SET aktif = 0 WHERE kode=%s",
                        (kode,)
                    )


            # Commit semua perubahan
            self.conn.commit()

            # Sukses -> inform user & reset cart + tampilan
            messagebox.showinfo("Sukses", f"Penjualan selesai.\nNota: {nota}\nGrand Total: {grand_total}")
            self.cart_items = []
            self.refresh_cart_view()
            self.label_grand_total.config(text="Grand Total: 0")
            # Kembalikan ke halaman jual kosong (optional)
            self.halaman_jual()

        except Error as e:
            # Jika error rollback dan beri pesan
            try:
                self.conn.rollback()
            except:
                pass
            messagebox.showerror("Error", f"Gagal memproses penjualan:\n{e}")

    # ---------------- Transaksi Pembelian ----------------
    def halaman_beli(self):
        self.clear_frame()
        self.cart_beli = []   # cart pembelian

        Tk.Label(
            self.main_frame, text="Transaksi Pembelian",
            font=("Book Antiqua", 20, "bold"),
            bg="#FFD1DC", fg="white"
        ).pack(pady=10)

        form = Tk.Frame(self.main_frame, bg="#FFD1DC", bd=2, relief="groove")
        form.pack(pady=8)

        self.var_beli_kode = Tk.StringVar()
        self.var_beli_qty = Tk.StringVar()
        self.var_beli_harga = Tk.StringVar()

        Tk.Label(form, text="Kode Barang").grid(row=0, column=0, padx=6, pady=6)
        Tk.Entry(form, textvariable=self.var_beli_kode, width=25).grid(row=0, column=1)

        Tk.Label(form, text="Jumlah").grid(row=1, column=0, padx=6, pady=6)
        Tk.Entry(form, textvariable=self.var_beli_qty, width=25).grid(row=1, column=1)

        Tk.Label(form, text="Harga Beli").grid(row=2, column=0, padx=6, pady=6)
        Tk.Entry(form, textvariable=self.var_beli_harga, width=25).grid(row=2, column=1)

        Tk.Button(
            form, text="Tambah ke Cart",
            bg="green", fg="white",
            command=self.add_item_beli
        ).grid(row=3, columnspan=2, pady=8)

        # ================= CART TABLE =================
        self.tree_beli = ttk.Treeview(
            self.main_frame,
            columns=("kode", "nama", "qty", "harga", "total"),
            show="headings", height=8
        )
        self.tree_beli.pack(pady=10)

        for col, txt in [
            ("kode", "Kode"),
            ("nama", "Nama"),
            ("qty", "Jumlah"),
            ("harga", "Harga Beli"),
            ("total", "Total")
        ]:
            self.tree_beli.heading(col, text=txt)

        # ================= GRAND TOTAL =================
        self.var_grand_total_beli = Tk.StringVar(value="0")

        total_frame = Tk.Frame(self.main_frame, bg="#FFD1DC")
        total_frame.pack(pady=6)

        Tk.Label(
            total_frame, text="Grand Total:",
            font=("Arial", 12, "bold"),
            bg="#FFD1DC"
        ).pack(side="left")

        Tk.Label(
            total_frame, textvariable=self.var_grand_total_beli,
            font=("Arial", 12, "bold"),
            fg="blue", bg="#FFD1DC"
        ).pack(side="left", padx=6)

        Tk.Button(
            self.main_frame, text="Proses Pembelian",
            bg="blue", fg="white",
            command=self.proses_pembelian
        ).pack(pady=8)

        Tk.Button(
            self.main_frame, text="Kembali",
            bg="red", fg="white",
            command=self.view_welcome
        ).pack()

    def add_item_beli(self):
        kode = self.var_beli_kode.get().strip()

        try:
            qty = int(self.var_beli_qty.get())
            harga = int(self.var_beli_harga.get())
        except ValueError:
            messagebox.showwarning("Validation", "Jumlah dan harga harus angka.")
            return

        if not kode or qty <= 0 or harga <= 0:
            messagebox.showwarning("Validation", "Input tidak valid.")
            return

        # cek barang
        self.cursor.execute("SELECT nama FROM data_barang WHERE kode=%s", (kode,))
        row = self.cursor.fetchone()
        if not row:
            messagebox.showwarning("Validation", "Kode barang tidak ditemukan.")
            return

        nama = row[0]

        # update jika sudah ada
        for item in self.cart_beli:
            if item["kode"] == kode:
                item["qty"] += qty
                item["harga"] = harga
                item["total"] = item["qty"] * harga
                self.refresh_cart_beli()
                return

        # insert baru
        self.cart_beli.append({
            "kode": kode,
            "nama": nama,
            "qty": qty,
            "harga": harga,
            "total": qty * harga
        })

        self.refresh_cart_beli()

    def refresh_cart_beli(self):
        for row in self.tree_beli.get_children():
            self.tree_beli.delete(row)

        grand_total = 0

        for it in self.cart_beli:
            self.tree_beli.insert("", "end", values=(
                it["kode"],
                it["nama"],
                it["qty"],
                it["harga"],
                it["total"]
            ))
            grand_total += it["total"]

        self.var_grand_total_beli.set(f"Rp {grand_total:,}")

    def proses_pembelian(self):
        if not self.cart_beli:
            messagebox.showwarning("Validation", "Cart masih kosong.")
            return

        faktur = f"F{datetime.now().strftime('%Y%m%d%H%M%S')}"
        grand_total = sum(it["total"] for it in self.cart_beli)

        try:
            # master
            self.cursor.execute(
                "INSERT INTO pembelian (faktur, grand_total_beli) VALUES (%s,%s)",
                (faktur, grand_total)
            )

            for it in self.cart_beli:
                kode = it["kode"]
                qty = it["qty"]
                harga = it["harga"]
                total = it["total"]

                # detail
                self.cursor.execute(
                    "INSERT INTO detail_beli (faktur, kode, jumlah, harga_beli, total_harga) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (faktur, kode, qty, harga, total)
                )

                # stock
                self.cursor.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                if self.cursor.fetchone():
                    self.cursor.execute(
                        "UPDATE stock SET jumlah = jumlah + %s WHERE kode=%s",
                        (qty, kode)
                    )
                else:
                    self.cursor.execute(
                        "INSERT INTO stock (kode, jumlah) VALUES (%s,%s)",
                        (kode, qty)
                    )

                # aktifkan barang
                self.cursor.execute(
                    "UPDATE data_barang SET aktif=1 WHERE kode=%s",
                    (kode,)
                )

                # update harga beli
                self.cursor.execute("SELECT idharga FROM harga WHERE kode=%s", (kode,))
                if self.cursor.fetchone():
                    self.cursor.execute(
                        "UPDATE harga SET harga_beli=%s WHERE kode=%s",
                        (harga, kode)
                    )
                else:
                    self.cursor.execute(
                        "INSERT INTO harga (kode, harga_beli, harga_jual) VALUES (%s,%s,%s)",
                        (kode, harga, 0)
                    )

            self.conn.commit()
            messagebox.showinfo(
                "Sukses",
                f"Pembelian berhasil\nFaktur: {faktur}\nTotal: Rp {grand_total:,}"
            )

            self.halaman_beli()

        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Gagal pembelian:\n{e}")

    # ---------------- Laporan / Listing Helpers ----------------
    def _open_list_window(self, title, cols, query, params=None):
        w = Tk.Toplevel(self.root)
        w.title(title)
        w.geometry("900x500")
        frame = Tk.Frame(w)
        frame.pack(fill="both", expand=True, padx=8, pady=8)

        tree = ttk.Treeview(frame, columns=cols, show="headings")
        tree.pack(side="left", fill="both", expand=True)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        vsb.pack(side="left", fill="y")
        tree.configure(yscroll=vsb.set)

        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, width=140, anchor="w")

        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            for r in self.cursor.fetchall():
                tree.insert("", "end", values=r)
        except Error as e:
            messagebox.showerror("Error", f"Gagal menampilkan {title}:\n{e}")

    def laporan_harga(self):
        q = """
            SELECT d.kode, d.nama, IFNULL(h.harga_beli,0) as harga_beli, IFNULL(h.harga_jual,0) as harga_jual
            FROM data_barang d LEFT JOIN harga h ON d.kode=h.kode
            WHERE d.hapus = 0
            ORDER BY d.nama
        """
        self._open_list_window("Laporan Harga", ("kode", "nama", "harga_beli", "harga_jual"), q)

    def laporan_penjualan(self):
        q = "SELECT idjual, nota, tanggal, grand_total_jual FROM penjualan ORDER BY tanggal DESC"
        self._open_list_window("Laporan Penjualan", ("id", "nota", "tanggal", "total"), q)

    def laporan_pembelian(self):
        q = "SELECT idbeli, faktur, tanggal, grand_total_beli FROM pembelian ORDER BY tanggal DESC"
        self._open_list_window("Laporan Pembelian", ("id", "faktur", "tanggal", "total"), q)

    def laporan_detail_jual(self):
        q = "SELECT iddetailjual, nota, kode, jumlah, total_harga FROM detail_jual ORDER BY iddetailjual DESC"
        self._open_list_window("Detail Jual", ("id", "nota", "kode", "jumlah", "harga"), q)

    def laporan_detail_beli(self):
        q = "SELECT iddetailbeli, faktur, kode, jumlah, harga_beli, total_harga FROM detail_beli ORDER BY iddetailbeli DESC"
        self._open_list_window("Detail Beli", ("id", "faktur", "kode", "jumlah", "harga", "total"), q)

# ---------------- Run App ----------------
if __name__ == "__main__":
    root = Tk.Tk()
    app = AplikasiInv(root)
    root.mainloop()