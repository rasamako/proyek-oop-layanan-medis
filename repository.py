import sqlite3

from models import PemeriksaanUmum, TindakanGigi, Laboratorium

class Repository:
    """Seluruh operasi SQL dipusatkan di kelas Repository (STI)."""

    def __init__(self, db_path="nama_database.db"):
        self.db_path = str(db_path)
        self._buat_tabel()

    def _koneksi(self):
        koneksi = sqlite3.connect(self.db_path)
        koneksi.row_factory = sqlite3.Row
        return koneksi

    def _buat_tabel(self):
        with self._koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS layanan_medis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tipe TEXT NOT NULL,
                    nama_pasien TEXT NOT NULL,
                    nama_layanan TEXT NOT NULL,
                    biaya_dasar INTEGER NOT NULL CHECK (biaya_dasar >= 0),
                    biaya_admin INTEGER NOT NULL DEFAULT 0 CHECK (biaya_admin >= 0),
                    biaya_bahan_medis INTEGER NOT NULL DEFAULT 0
                        CHECK (biaya_bahan_medis >= 0),
                    jumlah_sampel INTEGER NOT NULL DEFAULT 0
                        CHECK (jumlah_sampel >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def tambah(self, layanan):
        tambahan = layanan.data_tambahan()
        with self._koneksi() as conn:
            cursor = conn.execute("""
                INSERT INTO layanan_medis
                (tipe, nama_pasien, nama_layanan, biaya_dasar,
                 biaya_admin, biaya_bahan_medis, jumlah_sampel)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                layanan.jenis, layanan.nama_pasien, layanan.nama_layanan,
                layanan.biaya_dasar, tambahan.get("biaya_admin", 0),
                tambahan.get("biaya_bahan_medis", 0),
                tambahan.get("jumlah_sampel", 0)
            ))
            return cursor.lastrowid

    def ambil_semua(self):
        with self._koneksi() as conn:
            rows = conn.execute(
                "SELECT * FROM layanan_medis ORDER BY id DESC"
            ).fetchall()
        return [self._rehydrasi(row) for row in rows]

    def ambil_berdasarkan_id(self, id_data):
        with self._koneksi() as conn:
            row = conn.execute(
                "SELECT * FROM layanan_medis WHERE id = ?", (id_data,)
            ).fetchone()
        return self._rehydrasi(row) if row else None

    def _rehydrasi(self, row):
        data = dict(row)
        tipe = data["tipe"]
        # Nominal uang disimpan sebagai Rupiah (IDR) bilangan bulat.
        argumen_umum = (
            data["nama_pasien"], data["nama_layanan"], int(data["biaya_dasar"])
        )
        if tipe == "Pemeriksaan Umum":
            objek = PemeriksaanUmum(*argumen_umum, int(data["biaya_admin"]))
        elif tipe == "Tindakan Gigi":
            objek = TindakanGigi(*argumen_umum, int(data["biaya_bahan_medis"]))
        elif tipe == "Laboratorium":
            # Kolom jumlah_sampel dipakai bersama semua tipe (STI), sehingga
            # baris lama bisa berisi 0. Domain mewajibkan minimal 1 sampel.
            objek = Laboratorium(
                *argumen_umum, max(1, int(data["jumlah_sampel"] or 1))
            )
        else:
            raise ValueError(f"Jenis layanan tidak dikenal: {tipe}")
        objek.id_data = data["id"]
        return {"id": data["id"], "layanan": objek, "created_at": data["created_at"]}

    def ubah(self, id_data, layanan):
        tambahan = layanan.data_tambahan()
        with self._koneksi() as conn:
            cursor = conn.execute("""
                UPDATE layanan_medis
                SET tipe = ?, nama_pasien = ?, nama_layanan = ?, biaya_dasar = ?,
                    biaya_admin = ?, biaya_bahan_medis = ?, jumlah_sampel = ?
                WHERE id = ?
            """, (
                layanan.jenis, layanan.nama_pasien, layanan.nama_layanan,
                layanan.biaya_dasar, tambahan.get("biaya_admin", 0),
                tambahan.get("biaya_bahan_medis", 0),
                tambahan.get("jumlah_sampel", 0), id_data
            ))
            return cursor.rowcount > 0

    def hapus(self, id_data):
        with self._koneksi() as conn:
            cursor = conn.execute(
                "DELETE FROM layanan_medis WHERE id = ?", (id_data,)
            )
            return cursor.rowcount > 0
