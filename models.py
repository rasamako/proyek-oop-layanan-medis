from abc import ABC, abstractmethod

from uang import parse_rupiah

def _validasi_teks(nilai, nama):
    if not isinstance(nilai, str) or not nilai.strip():
        raise ValueError(f"{nama} wajib diisi.")
    return nilai.strip()


def _validasi_angka(nilai, nama, minimum=0):
    try:
        angka = float(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama} harus berupa angka.") from None
    if angka < minimum:
        raise ValueError(f"{nama} tidak boleh kurang dari {minimum}.")
    return angka


class LayananMedis(ABC):
    """Kelas induk abstrak untuk seluruh jenis layanan klinik."""

    # Diisi oleh Repository saat rehydration agar objek hasil rekonstruksi
    # tetap membawa identitas barisnya di basis data.
    id_data = None

    def __init__(self, nama_pasien, nama_layanan, biaya_dasar):
        self.__nama_pasien = _validasi_teks(nama_pasien, "Nama pasien")
        self.__nama_layanan = _validasi_teks(nama_layanan, "Nama layanan")
        self.__biaya_dasar = parse_rupiah(biaya_dasar, "Biaya dasar")

    @property
    def nama_pasien(self):
        return self.__nama_pasien

    @nama_pasien.setter
    def nama_pasien(self, nilai):
        self.__nama_pasien = _validasi_teks(nilai, "Nama pasien")

    @property
    def nama_layanan(self):
        return self.__nama_layanan

    @nama_layanan.setter
    def nama_layanan(self, nilai):
        self.__nama_layanan = _validasi_teks(nilai, "Nama layanan")

    @property
    def biaya_dasar(self):
        return self.__biaya_dasar

    @biaya_dasar.setter
    def biaya_dasar(self, nilai):
        self.__biaya_dasar = parse_rupiah(nilai, "Biaya dasar")

    @property
    @abstractmethod
    def jenis(self):
        pass

    @abstractmethod
    def hitung_total_biaya(self):
        pass

    def data_tambahan(self):
        return {}


class PemeriksaanUmum(LayananMedis):
    def __init__(self, nama_pasien, nama_layanan, biaya_dasar, biaya_admin):
        super().__init__(nama_pasien, nama_layanan, biaya_dasar)
        self.__biaya_admin = parse_rupiah(biaya_admin, "Biaya admin")

    @property
    def biaya_admin(self):
        return self.__biaya_admin

    @biaya_admin.setter
    def biaya_admin(self, nilai):
        self.__biaya_admin = parse_rupiah(nilai, "Biaya admin")

    @property
    def jenis(self):
        return "Pemeriksaan Umum"

    def hitung_total_biaya(self):
        return self.biaya_dasar + self.biaya_admin

    def data_tambahan(self):
        return {"biaya_admin": self.biaya_admin}


class TindakanGigi(LayananMedis):
    def __init__(self, nama_pasien, nama_layanan, biaya_dasar, biaya_bahan_medis):
        super().__init__(nama_pasien, nama_layanan, biaya_dasar)
        self.__biaya_bahan_medis = parse_rupiah(
            biaya_bahan_medis, "Biaya bahan medis"
        )

    @property
    def biaya_bahan_medis(self):
        return self.__biaya_bahan_medis

    @biaya_bahan_medis.setter
    def biaya_bahan_medis(self, nilai):
        self.__biaya_bahan_medis = parse_rupiah(nilai, "Biaya bahan medis")

    @property
    def jenis(self):
        return "Tindakan Gigi"

    def hitung_total_biaya(self):
        return self.biaya_dasar + self.biaya_bahan_medis

    def data_tambahan(self):
        return {"biaya_bahan_medis": self.biaya_bahan_medis}


class Laboratorium(LayananMedis):
    def __init__(self, nama_pasien, nama_layanan, biaya_dasar, jumlah_sampel):
        super().__init__(nama_pasien, nama_layanan, biaya_dasar)
        angka = _validasi_angka(jumlah_sampel, "Jumlah sampel", minimum=1)
        if not angka.is_integer():
            raise ValueError("Jumlah sampel harus berupa bilangan bulat.")
        self.__jumlah_sampel = int(angka)

    @property
    def jumlah_sampel(self):
        return self.__jumlah_sampel

    @jumlah_sampel.setter
    def jumlah_sampel(self, nilai):
        angka = _validasi_angka(nilai, "Jumlah sampel", minimum=1)
        if not angka.is_integer():
            raise ValueError("Jumlah sampel harus berupa bilangan bulat.")
        self.__jumlah_sampel = int(angka)

    @property
    def jenis(self):
        return "Laboratorium"

    def hitung_total_biaya(self):
        return self.biaya_dasar * self.jumlah_sampel

    def data_tambahan(self):
        return {"jumlah_sampel": self.jumlah_sampel}
