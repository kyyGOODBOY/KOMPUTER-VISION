# Panduan Aplikasi Filter Foto Sederhana (Instagram-like)

Aplikasi ini ditulis dalam Python menggunakan OpenCV dan Tkinter, dan menyediakan antarmuka grafis (GUI) untuk menerapkan berbagai filter pada foto. 

## Fitur Utama

1. **Memuat foto dari file**
2. **Enam filter dasar**:
   - Grayscale
   - Sepia
   - Negative
   - Brightness+ (kecerahan)
   - Vignette
   - Blur artistik
3. **Preview semua filter** dalam grid 2×3
4. **Memilih filter** lewat menu dropdown
5. **Mengatur intensitas** filter menggunakan trackbar
6. **Penambahan border dan watermark** otomatis saat menyimpan
7. **Menyimpan hasil final** dengan kualitas optimal (JPEG 100%)

## Persiapan

1. Pastikan Python 3.8+ terpasang.
2. Aktifkan virtual environment (opsional) di folder workspace:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Instal dependensi:
   ```powershell
   pip install -r requirements.txt
   ```
   (`requirements.txt` sudah mencakup `opencv-python` dan `Pillow`).

## Menjalankan Aplikasi

1. Buka terminal di folder workspace.
2. Jalankan script:
   ```powershell
   python instagram_filter.py
   ```
3. Jendela GUI akan muncul.

## Cara Menggunakan

1. Klik tombol **Load Foto** dan pilih file gambar (PNG / JPG / JPEG / BMP).
2. Setelah foto dimuat, preview semua enam filter akan ditampilkan dalam grid 2×3.
3. Pilih filter yang diinginkan melalui menu dropdown "Pilih Filter".
4. Atur intensitas filter dengan menggeser trackbar (0 = tanpa efek, 1 = penuh).
   - Filter kecerahan berlaku sebagai perubahan value HSV.
   - Blur menggunakan kernel Gaussian dengan ukuran yang proporsional.
5. Hasil preview akan muncul di bawah kontrol.
6. Jika sudah cocok, klik **Simpan Hasil**.
   - Border putih dan watermark `@copilot` akan ditambahkan secara otomatis.
   - Pilih lokasi dan format file (JPEG/PNG) untuk menyimpan. Kualitas JPEG diset 100%.

## Komponen Kode (ringkasan)

- `apply_grayscale`, `apply_sepia`, `apply_negative`, `apply_brightness`, `apply_vignette`, `apply_blur`
  – fungsi filter dengan parameter intensitas.
- `InstagramFilterApp` – kelas utama GUI berbasis Tkinter.
- `show_previews` – menampilkan enam contoh filter berskala kecil.
- `save_image` – menambahkan border & watermark lalu menyimpan.

> Catatan: Anda dapat mengubah `watermark_text` atau `border_size` di fungsi `add_border_and_watermark`
> sesuai kebutuhan.

## Kustomisasi dan Pengembangan Lebih Lanjut

- Tambahkan filter baru dengan menulis fungsi serupa dan mendaftarkannya di `filter_names`.
- Ubah tata letak GUI atau ukuran thumbnail di `show_previews`.
- Implementasikan undo/redo atau integrasi dengan kamera webcam.

---

Semoga aplikasi ini membantu dalam latihan komputasi visi! Jika perlu bantuan lebih lanjut, silakan hubungi instruktur atau lihat dokumentasi OpenCV.
