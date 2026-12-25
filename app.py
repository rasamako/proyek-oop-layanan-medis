import os

from flask import Flask, render_template, request, redirect, url_for, flash

from models import PemeriksaanUmum, TindakanGigi, Laboratorium
from repository import Repository
from uang import ribuan, rupiah

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "dev-secret-key-ganti-di-produksi"
)
repo = Repository("nama_database.db")
app.add_template_filter(ribuan)
app.add_template_filter(rupiah)


def buat_objek(form):
    jenis = form.get("jenis", "").strip()
    nama_pasien = form.get("nama_pasien", "")
    nama_layanan = form.get("nama_layanan", "")
    biaya_dasar = form.get("biaya_dasar", "")
    if jenis == "Pemeriksaan Umum":
        return PemeriksaanUmum(
            nama_pasien, nama_layanan, biaya_dasar, form.get("biaya_admin", "")
        )
    if jenis == "Tindakan Gigi":
        return TindakanGigi(
            nama_pasien, nama_layanan, biaya_dasar,
            form.get("biaya_bahan_medis", "")
        )
    if jenis == "Laboratorium":
        return Laboratorium(
            nama_pasien, nama_layanan, biaya_dasar, form.get("jumlah_sampel", "")
        )
    raise ValueError("Jenis layanan harus dipilih.")


@app.route("/")
def index():
    daftar = repo.ambil_semua()
    total_pendapatan = sum(item["layanan"].hitung_total_biaya() for item in daftar)
    ringkasan = {}
    for item in daftar:
        jenis = item["layanan"].jenis
        info = ringkasan.setdefault(jenis, {"jumlah": 0, "total": 0})
        info["jumlah"] += 1
        info["total"] += item["layanan"].hitung_total_biaya()
    return render_template(
        "index.html", daftar=daftar, total_pendapatan=total_pendapatan,
        ringkasan=ringkasan
    )


@app.route("/tambah", methods=["POST"])
def tambah():
    try:
        repo.tambah(buat_objek(request.form))
        flash("Data layanan berhasil ditambahkan.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("index"))


@app.route("/edit/<int:id_data>", methods=["GET", "POST"])
def edit(id_data):
    data = repo.ambil_berdasarkan_id(id_data)
    if not data:
        flash("Data tidak ditemukan.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        try:
            repo.ubah(id_data, buat_objek(request.form))
            flash("Data layanan berhasil diperbarui.", "success")
            return redirect(url_for("index"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("edit.html", data=data)


@app.route("/hapus/<int:id_data>", methods=["POST"])
def hapus(id_data):
    if repo.hapus(id_data):
        flash("Data layanan berhasil dihapus.", "success")
    else:
        flash("Data tidak ditemukan.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")
