"""Aturan tunggal untuk membaca dan menampilkan nominal Rupiah (IDR)."""
import re

BATAS_RUPIAH = 1_000_000_000_000  # Rp1 triliun per isian

# Opsional "Rp", angka polos atau bertitik ribuan, opsional ",00" / ",-".
_POLA = re.compile(
    r"(?:rp\.?\s*)?(\d+|\d{1,3}(?:\.\d{3})+)(?:,00|,-)?",
    re.IGNORECASE | re.ASCII,
)


def parse_rupiah(nilai, nama="Nominal"):
    """Ubah masukan menjadi int Rupiah. Titik = pemisah ribuan."""
    salah = ValueError(
        f"{nama} harus berupa Rupiah bulat, contoh: 150000 atau 150.000."
    )
    if isinstance(nilai, str):
        cocok = _POLA.fullmatch(nilai.strip())
        if not cocok:
            raise salah
        angka = int(cocok.group(1).replace(".", ""))
    elif isinstance(nilai, int) and not isinstance(nilai, bool):
        angka = nilai
    elif isinstance(nilai, float) and nilai.is_integer():
        angka = int(nilai)
    else:
        raise salah
    if angka < 0:
        raise ValueError(f"{nama} tidak boleh negatif.")
    if angka > BATAS_RUPIAH:
        raise ValueError(f"{nama} tidak boleh lebih dari {rupiah(BATAS_RUPIAH)}.")
    return angka


def ribuan(nilai):
    """150000 -> '150.000'. Teks ketikan pengguna dikembalikan apa adanya."""
    if isinstance(nilai, str):
        return nilai
    return f"{int(nilai):,}".replace(",", ".")


def rupiah(nilai):
    """150000 -> 'Rp150.000'."""
    return f"Rp{ribuan(int(nilai))}"
