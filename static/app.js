// Cegah pengiriman ulang kalo refresh: nonaktifkan tombol setelah form dikirim.
document.querySelectorAll('form').forEach(function (form) {
  form.addEventListener('submit', function (event) {
    if (event.defaultPrevented) return; // mis. konfirmasi hapus dibatalkan
    var tombol = form.querySelector('button[type="submit"]');
    if (!tombol) return;
    tombol.dataset.labelAsli = tombol.textContent;
    tombol.disabled = true;
    tombol.textContent = 'Memproses...';
  });
});

// Kembalikan tombol saat halaman dipulihkan dari cache (tombol back/forward).
window.addEventListener('pageshow', function () {
  document.querySelectorAll('form button[type="submit"]').forEach(function (tombol) {
    if (tombol.dataset.labelAsli) {
      tombol.textContent = tombol.dataset.labelAsli;
      delete tombol.dataset.labelAsli;
    }
    tombol.disabled = false;
  });
});
