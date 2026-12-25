# Sistem Manajemen Layanan Klinik

Aplikasi web Flask + SQLite untuk mencatat layanan medis pasien dan
menghitung total biayanya. Proyek ini dibuat untuk tugas akhir mata kuliah
Pemrograman Berorientasi Objek (Python), dengan Repository Pattern, Single
Table Inheritance (STI), dan rehydration objek.

## Anggota Kelompok

| No | Nama | NIM |
| -- | ---- | --- |
| 1 | Muhammad Nailul Falaq | 25063027 |
| 2 | Muhammad Yoni Saputra | 25063008 |
| 3 | Fawwaz Rakha Prabaswara | 25063039 |
| 4 | Satria Muhammad is Prayogaswara | 25063031 |

## Fitur Utama

- Tambah layanan lewat formulir; kolom khusus berubah mengikuti jenis yang dipilih.
- Halaman utama menampilkan daftar layanan, rincian khusus per jenis, dan total biaya dari metode polimorfik.
- Data bisa diubah lewat halaman edit atau dihapus setelah konfirmasi.
- Input kosong, bukan angka, atau negatif ditolak; pesan `ValueError` ditampilkan di halaman.
- Di atas tabel ada total keseluruhan dan total untuk tiap jenis layanan.
- Klik dua kali tidak menggandakan data: tombol submit dinonaktifkan sementara saat formulir dikirim.

## Arsitektur

```
app.py            Controller Flask: rute HTTP & pemanggilan Repository
models.py         Domain OOP murni: kelas abstrak + 3 kelas turunan
repository.py     Semua kueri SQL: STI, CRUD, rehydration
uang.py           Helper format/parsing nominal Rupiah (IDR)
templates/        Tampilan HTML (index, edit)
static/           CSS dan JavaScript (format input Rupiah)
nama_database.db  Basis data SQLite (dibuat otomatis saat pertama dijalankan)
```

SQL hanya ada di `repository.py`:

1. `models.py` tidak mengimpor `sqlite3` atau `flask` (validasi nominal uang memakai helper `uang.py`).
2. `app.py` hanya mengurus rute HTTP dan memanggil Repository.
3. Template hanya menampilkan data, tanpa kueri SQL.

### Hirarki Kelas

```
LayananMedis (abstract)
├── PemeriksaanUmum   (biaya_admin)        -> total = biaya_dasar + biaya_admin
├── TindakanGigi      (biaya_bahan_medis)  -> total = biaya_dasar + biaya_bahan_medis
└── Laboratorium      (jumlah_sampel)     -> total = biaya_dasar × jumlah_sampel
```

## Persyaratan

- Python 3.10 atau lebih baru
- Flask 3.1.3 (lihat `requirements.txt`)

## Cara Menjalankan

### Linux / macOS

```bash
cd proyek_oop_layananmedis

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

### Windows (PowerShell)

```powershell
cd proyek_oop_layananmedis

py -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```

Jika muncul kebijakan eksekusi PowerShell, jalankan:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Windows (Command Prompt / CMD)

```cmd
cd proyek_oop_layananmedis

py -m venv .venv
.\.venv\Scripts\activate.bat

pip install -r requirements.txt
python app.py
```

Setelah server berjalan, buka <http://127.0.0.1:5000> di browser.

> Basis data `nama_database.db` dan tabelnya dibuat otomatis saat aplikasi
> pertama kali dijalankan.

## Cara Menggunakan

1. Pilih **jenis layanan** pada formulir; kolom khusus akan muncul otomatis.
2. Isi nama pasien, nama layanan, dan biaya dasar.
3. Klik **+ Simpan layanan**.
4. Gunakan **Edit** atau **Hapus** pada setiap baris tabel.
5. Total biaya muncul di tabel dan di ringkasan atas halaman.

> Input nominal biaya menerima format Rupiah bulat, misalnya `150000`, `150.000`, `Rp150.000`, atau `150000,00`. Nilai desimal/sen ditolak.

## Pengaturan Opsional

| Variabel lingkungan | Default | Keterangan |
| ------------------- | ------- | ---------- |
| `SECRET_KEY` | `dev-secret-key-ganti-di-produksi` | Kunci sesi Flask; ganti saat deploy. |
| `FLASK_DEBUG` | `1` | Set `0` untuk mematikan mode debug. |

Contoh di Linux:

```bash
SECRET_KEY="kunci-rahasia" FLASK_DEBUG=0 python app.py
```

## Skema Basis Data

Satu tabel `layanan_medis` dengan kolom diskriminator `tipe`:

| Kolom | Tipe | Keterangan |
| ----- | ---- | ---------- |
| `id` | INTEGER PK | Kunci utama otomatis |
| `tipe` | TEXT | Diskriminator jenis layanan (STI) |
| `nama_pasien` | TEXT | Nama pasien |
| `nama_layanan` | TEXT | Nama layanan |
| `biaya_dasar` | INTEGER | Biaya dasar Rupiah (IDR), bilangan bulat `>= 0` |
| `biaya_admin` | INTEGER | Khusus Pemeriksaan Umum (IDR) |
| `biaya_bahan_medis` | INTEGER | Khusus Tindakan Gigi (IDR) |
| `jumlah_sampel` | INTEGER | Khusus Laboratorium |
| `created_at` | TEXT | Waktu data dibuat |

> Nominal uang disimpan sebagai **integer Rupiah (IDR, tanpa desimal)**. Input desimal ditolak oleh validasi domain (`ValueError`).

## Lisensi

Proyek ini dilisensikan di bawah [MIT License](LICENSE).
