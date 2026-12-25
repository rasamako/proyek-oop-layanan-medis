// Menambahkan titik ribuan saat mengetik. Server tetap yang memvalidasi.
document.querySelectorAll('input.rupiah').forEach(function (input) {
  input.addEventListener('input', function (event) {
    const teks = input.value;
    // Jangan ubah teks yang bisa berarti lain (koma, huruf, tempelan "150.5").
    if (!/^[\d.]*$/.test(teks)) return;
    const tempel = /Paste|Drop|Replacement/.test(event.inputType || '');
    if (tempel && !/^(\d+|\d{1,3}(\.\d{3})+)$/.test(teks)) return;

    const digitSebelumKursor = teks.slice(0, input.selectionStart).replace(/\./g, '').length;
    const baru = teks.replace(/\./g, '').replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    input.value = baru;

    let posisi = 0;
    for (let n = 0; posisi < baru.length && n < digitSebelumKursor; posisi++) {
      if (baru[posisi] !== '.') n++;
    }
    input.setSelectionRange(posisi, posisi);
  });
});
