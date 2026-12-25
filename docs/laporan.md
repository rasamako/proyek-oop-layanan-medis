# Laporan Proyek Akhir Pemrograman Berorientasi Objek: Sistem Manajemen Layanan Klinik

Aplikasi web Flask dengan SQLite dan Repository Pattern. Model OOP tetap terpisah dari SQL.

> Nama pasien pada data contoh di basis data adalah nama karangan.

## Bagian 1: Identitas Kelompok & Deskripsi Aplikasi

| No | Nama | NIM |
| -- | --- | --- |
| 1 | Muhammad Nailul Falaq | 25063027 |
| 2 | Muhammad Yoni Saputra | 25063008 |
| 3 | Fawwaz Rakha Prabaswara | 25063039 |
| 4 | Satria Muhammad is Prayogaswara | 25063031 |

**Tautan (URL) Repositori GitHub:** `<tautan repositori GitHub>`

Admin Klinik mencatat layanan yang diberikan ke pasien dan memilih jenisnya.
Total biaya lalu dihitung dengan aturan yang berbeda untuk tiap jenis.
Pemeriksaan Umum memakai biaya dasar ditambah admin, Tindakan Gigi ditambah
biaya bahan medis, dan Laboratorium mengalikan biaya dasar dengan jumlah
sampel.

Data disimpan di SQLite lewat Repository, jadi tetap ada setelah server
dimatikan (Ctrl+C) dan dijalankan lagi.

## Perancangan Sistem (Use Case Diagram & Class Diagram)

Kedua diagram digambar dari kode final (`app.py`, `models.py`, dan
`repository.py`), jadi nama kelas, metode, dan rute sama dengan yang
dipakai aplikasi.

### 1. Use Case Diagram

Admin Klinik adalah satu-satunya aktor. Validasi Input tidak disambungkan ke
aktor. Ia hanya dipanggil oleh Menambah Layanan dan Mengubah Layanan lewat
`<<include>>`:

<img src="diagrams/use-case-diagram.png" alt="Use Case Diagram" width="640" style="border:1px solid #d0d7de; border-radius:6px; background:#ffffff;">

Penjelasan Use Case & Kaidah UML:

- **Menambah Layanan** menyimpan layanan baru dari formulir halaman utama. Diagram menunjukkan tiga jenis yang bisa dipilih: Pemeriksaan Umum, Tindakan Gigi, dan Laboratorium.
- **Validasi Input** adalah sub-use case `<<include>>`; tidak punya garis langsung ke aktor.
- **Mengubah Layanan** membuka halaman edit untuk satu baris berdasarkan `id`, lalu menyimpan hasilnya melalui Repository.
- **Menghapus Layanan** menghapus satu baris berdasarkan `id`. Browser meminta konfirmasi lebih dulu.
- **Melihat Daftar Layanan & Total Biaya** menampilkan objek hasil rehydration, rincian khusus tiap jenis, dan total `hitung_total_biaya()`.

**Catatan Akademik (Skenario Use Case):** Aturan per kolom, misalnya biaya tidak boleh negatif, ditulis di Alternative Flow pada Spesifikasi Use Case. Aturan itu sengaja tidak digambar sebagai oval tersendiri.

**Spesifikasi Use Case: Menambah Layanan**

| Komponen | Keterangan |
| -------- | ---------- |
| Aktor | Admin Klinik |
| Precondition | Halaman utama terbuka dan formulir tambah layanan tersedia. |
| Main Flow | 1. Admin memilih jenis layanan. 2. Admin mengisi nama pasien, nama layanan, biaya dasar, dan atribut khusus sesuai jenis. 3. Admin mengirimkan formulir. 4. Sistem menjalankan `<<include>>` **Validasi Input**. 5. Repository menyimpan objek ke SQLite. 6. Sistem menampilkan kembali daftar layanan. |
| Alternative Flow | Kalau ada field yang kosong, bukan angka, atau bernilai negatif, konstruktor domain membangkitkan `ValueError`. Sistem menampilkan pesan error dan tidak menyimpan data. |
| Postcondition | Satu baris layanan baru tersimpan pada tabel `layanan_medis`, atau tidak terjadi perubahan apa pun apabila validasi gagal. |

### 2. Class Diagram

Diagram kelas berikut menunjukkan pewarisan dari `LayananMedis` ke tiga kelas
turunannya, atribut private dengan penanda `{abstract}` pada metode abstrak,
dan dependency `Repository` ke `LayananMedis`. Nama di diagram sama dengan
nama di `models.py` dan `repository.py`:

<img src="diagrams/class-diagram.png" alt="Class Diagram" width="1020" style="border:1px solid #d0d7de; border-radius:6px; background:#ffffff;">

Keterangan Notasi UML:

- **+ (Public):** atribut dan metode yang biasa diakses dari luar kelas; contohnya `id_data` dan getter `nama_pasien()`, `biaya_dasar()`, `jumlah_sampel`. Repository juga mengekspos `tambah()`, `ambil_semua()`, `ubah()`, dan `hapus()`.
- **- (Private):** `__biaya_dasar`, `__biaya_admin`, `__biaya_bahan_medis`, dan `__jumlah_sampel` hanya bisa diubah lewat setter `@property` yang memvalidasi nilai. `_koneksi()`, `_buat_tabel()`, dan `_rehydrasi()` juga internal Repository.
- **`<<abstract>>` & `{abstract}`:** `LayananMedis` dan metode `jenis()` serta `hitung_total_biaya()` ditandai abstract; ketiga kelas turunan wajib mengimplementasikannya.
- **- - - > (`<<use>>` / Dependency):** garis putus-putus dari `Repository` ke `LayananMedis` berarti Repository bergantung pada entitas model untuk menyimpan dan membangun ulang objek. `models.py` tidak tahu apa pun soal SQLite.
- **Garis Pewarisan (Generalization):** panah segitiga kosong menghubungkan ketiga kelas turunan ke `LayananMedis`.

## Bagian 2: Konsep Kunci (Pemetaan OOP ke Database Relasional)

Empat konsep menghubungkan model OOP dengan tabel SQLite.

- **Object-Relational Impedance Mismatch:** OOP mengenal kelas, pewarisan, enkapsulasi, dan polimorfisme. Tabel relasional hanya punya baris dan kolom. Keduanya tidak langsung cocok, jadi perlu cara menerjemahkan yang satu ke yang lain.
- **Repository Pattern:** Repository menjadi perantara antara model dan SQLite. Semua SQL dikumpulkan di satu kelas ini, jadi `models.py` tidak perlu tahu soal database.
- **Single Table Inheritance (STI):** Ketiga kelas turunan disimpan dalam satu tabel, `layanan_medis`. Kolom `tipe` membedakan barisnya. Kolom `biaya_admin`, `biaya_bahan_medis`, dan `jumlah_sampel` menampung atribut khusus masing-masing jenis.
- **Object Rehydration (Deserialisasi):** Saat data dibaca, baris diubah kembali menjadi objek dari kelas aslinya: `PemeriksaanUmum`, `TindakanGigi`, atau `Laboratorium`. Objek itu membawa `id_data`, jadi `hitung_total_biaya()` dan `jenis()` bisa dipanggil seperti biasa.

## Bagian 3: Arsitektur Proyek

Struktur proyeknya seperti ini:

```
proyek_oop_layananmedis/
├── models.py          <-- Tetap murni logika OOP (tidak mengimpor sqlite3/flask)
├── repository.py      <-- Jembatan konversi Objek <-> Database SQLite (STI)
├── app.py             <-- Controller Flask (memanggil metode Repository)
├── uang.py            <-- Helper parsing/format nominal Rupiah (IDR)
├── requirements.txt   <-- Daftar dependensi Python (Flask)
├── nama_database.db   <-- Otomatis dibuat oleh SQLite saat aplikasi dijalankan
├── static/            <-- Berkas CSS dan JavaScript pendukung (termasuk rupiah.js)
└── templates/
    ├── index.html     <-- Antarmuka halaman utama (formulir + tabel)
    └── edit.html      <-- Antarmuka formulir ubah data
```

`models.py` tidak berisi SQL sama sekali, begitu juga template. Itulah
Separation of Concerns di proyek ini. Kalau cara penyimpanannya diganti,
cukup `repository.py` yang berubah. Semua DDL (`CREATE TABLE IF NOT EXISTS`)
dan DML (`INSERT`, `SELECT`, `UPDATE`, `DELETE`) ada di Repository. Normalisasi
nominal Rupiah (IDR) dipusatkan di `uang.py` agar aturan format/validasi uang
konsisten di model dan tampilan.

## Bagian 4: Flowchart & Pseudocode

Alurnya selalu lewat pemeriksaan yang sama. Formulir masuk ke `buat_objek()`,
validasi terjadi di constructor, baru Repository menyimpan. Setelah redirect,
baris dibaca ulang dan di-rehydrate sebelum totalnya dihitung:

<img src="diagrams/flowchart.png" alt="Flowchart" width="600" style="border:1px solid #d0d7de; border-radius:6px; background:#ffffff;">

### Pseudocode Validasi Input (Create / Update)

```
function buat_objek(form):
    jenis = form["jenis"]
    if jenis == "Pemeriksaan Umum":
        return PemeriksaanUmum(nama_pasien, nama_layanan, biaya_dasar, form["biaya_admin"])
    if jenis == "Tindakan Gigi":
        return TindakanGigi(nama_pasien, nama_layanan, biaya_dasar, form["biaya_bahan_medis"])
    if jenis == "Laboratorium":
        return Laboratorium(nama_pasien, nama_layanan, biaya_dasar, form["jumlah_sampel"])
    raise ValueError("Jenis layanan harus dipilih.")

function tambah_layanan(form):
    try:
        objek = buat_objek(form)        # constructor memvalidasi seluruh field
        repository.tambah(objek)        # INSERT hanya jika validasi lolos
        flash("Data layanan berhasil ditambahkan.")
    except ValueError as error:
        flash(str(error))               # pesan galat, tidak ada data tersimpan
    redirect ke halaman utama
```

Jalur edit memakai proses yang sama lewat `repository.ubah(id_data, objek)`.
Bedanya, baris yang diubah ditentukan `id` di URL. Kalau validasi gagal,
halaman edit menampilkan kembali nilai yang baru saja diketik pengguna.

### Pseudocode Perhitungan Metode Polimorfik

```
class LayananMedis (abstract):
    abstract jenis()
    abstract hitung_total_biaya()

class PemeriksaanUmum:
    hitung_total_biaya() = biaya_dasar + biaya_admin

class TindakanGigi:
    hitung_total_biaya() = biaya_dasar + biaya_bahan_medis

class Laboratorium:
    hitung_total_biaya() = biaya_dasar * jumlah_sampel
```

Kode pemanggil tidak perlu memeriksa jenis; cukup panggil
`layanan.hitung_total_biaya()`. Implementasi yang berjalan bergantung pada
kelas objek hasil rehydration.

### Pseudocode Rehydration Objek

```
function _rehydrasi(row):
    data = row sebagai dictionary
    tipe = data["tipe"]
    argumen_umum = (data["nama_pasien"], data["nama_layanan"], data["biaya_dasar"])

    if tipe == "Pemeriksaan Umum":
        objek = PemeriksaanUmum(argumen_umum, data["biaya_admin"])
    elif tipe == "Tindakan Gigi":
        objek = TindakanGigi(argumen_umum, data["biaya_bahan_medis"])
    elif tipe == "Laboratorium":
        objek = Laboratorium(argumen_umum, data["jumlah_sampel"])

    objek.id_data = data["id"]          # identitas baris dibawa ke objek Python
    return { id: data["id"], layanan: objek, created_at: data["created_at"] }
```

## Bagian 5: Tahap Pengujian Persistensi Data

Pengujian mencakup inisialisasi database, CRUD, restart server, dan dua kasus
validasi domain:

| No | Skenario Uji | Langkah Pengujian | Hasil yang Diharapkan |
| -- | ------------ | ----------------- | --------------------- |
| 1 | Inisialisasi Otomatis Database | Jalankan perintah `python app.py` pada terminal direktori proyek. | Berkas fisik `nama_database.db` otomatis terbuat dengan skema tabel `layanan_medis`. |
| 2 | Simpan & Deserialisasi Objek (Rehydration) | Tambahkan 1 data Pemeriksaan Umum, 1 data Tindakan Gigi, dan 1 data Laboratorium melalui formulir web, lalu cek daftar tabel. | Data berhasil direkonstruksi menjadi objek kelas turunan yang asli beserta `id_data`; kalkulasi total biaya polimorfik berjalan tepat pada ketiga jenis. |
| 3 | Pengujian Create & Read | Setelah data tersimpan, muat ulang halaman utama. | Tabel menampilkan atribut umum, ringkasan atribut khusus masing-masing jenis, waktu pencatatan, serta total biaya. |
| 4 | Pengujian Update | Tekan tombol Edit pada satu baris, ubah nilai dan jenis layanan, lalu simpan. | Data berubah sesuai `id` baris yang dipilih dan tersimpan kembali ke SQLite melalui Repository. |
| 5 | Pengujian Delete | Tekan tombol Hapus pada satu baris dan konfirmasikan. | Baris hilang dari tabel dan terhapus dari basis data berdasarkan `id`. |
| 6 | Uji Persistensi Data (Server Restart) | Hentikan server Flask via Ctrl + C, jalankan kembali `python app.py`, lalu muat ulang halaman. | Seluruh data yang dimasukkan sebelum restart tetap tampil tanpa kehilangan data. |
| 7 | Validasi Enkapsulasi Domain | Kirim input formulir dengan nilai `biaya_dasar` negatif, atau nominal desimal (mis. `1000.5`) karena uang menggunakan Rupiah (IDR) bilangan bulat. | Ditangkap oleh validasi `models.py` (`ValueError`), pesan error muncul, kueri insert dibatalkan. |
| 8 | Validasi Atribut Khusus | Kirim jumlah sampel `0` atau bukan bilangan bulat (mis. `1.5`) untuk jenis Laboratorium. | Ditangkap oleh validasi `ValueError`, pesan error muncul, data tidak tersimpan. |
| 9 | Pencegahan Kirim Ganda | Klik tombol simpan dua kali secara cepat. | Tombol submit dinonaktifkan selama proses pengiriman sehingga hanya satu data yang tersimpan. |

## Bagian 6: Tangkapan Layar Antarmuka & Kode Program

| Bukti | Tangkapan Layar |
| ----- | --------------- |
| Inisialisasi database (`nama_database.db` terbentuk) | ![Inisialisasi DB](screenshots/Create_db.png) |
| Halaman daftar layanan (formulir tambah & tabel) | ![Daftar layanan](screenshots/Read.png) |
| Halaman edit layanan | ![Edit layanan](screenshots/Update.png) |
| Hapus satu baris (dengan konfirmasi) | ![Hapus satu baris](screenshots/x_Delete.png) |
| Kode program `app.py` | ![Kode app.py](screenshots/1.app.png) |
| Kode program `models.py` | ![Kode models.py](screenshots/2.models.png) |
| Kode program `repository.py` | ![Kode repository.py](screenshots/3.repository.png) |
| Isi tabel basis data `layanan_medis` (SQLite Viewer) | ![Isi tabel basis data](screenshots/4.SQLite_viewer.png) |
