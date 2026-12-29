# 💌 Dear Azzahra

Aplikasi Android (dan desktop) berbentuk *surat cinta interaktif* yang dibuat dengan Python dan Kivy. Pengguna diajak membuka surat, melihat galeri kenangan, dan membaca pesan rahasia di akhir.

> *"Karena kamu adalah segalanya."*

## ✨ Fitur

- **Splash screen** dengan bar loading dan musik latar yang otomatis diputar.
- **Home** dengan animasi mawar yang mekar dan kembali menutup secara berulang.
- **Surat** yang diketik perlahan. Sentuh layar untuk langsung menampilkan seluruh teks.
- **Galeri "Our Memories"** dengan bingkai scrapbook, transisi fade + zoom, dan kilauan emas yang melayang. Bisa digeser ke kiri atau kanan.
- **Pesan rahasia** dalam kartu gelap di atas latar bunga.
- **Layar penutup** "I LOVE YOU" dengan tombol untuk mengulang dari awal.
- Mendukung tombol Back Android untuk kembali ke layar sebelumnya.

## 🛠️ Teknologi

- [Python 3](https://www.python.org/)
- [Kivy 2.3.0](https://kivy.org/) untuk UI, animasi, dan audio
- [Buildozer](https://buildozer.readthedocs.io/) untuk membangun APK Android

## 📁 Struktur Proyek

```
DearAzzahra/
├── main.py            # Seluruh logika dan layar aplikasi
├── buildozer.spec     # Konfigurasi build Android
├── background.mp3     # Musik latar
├── couple1.jpg        # Foto untuk galeri
├── couple2.jpg
├── couple3.jpg
├── crown.jpg          # Gambar siluet putri di splash dan penutup
├── frame_cream.jpg    # Bingkai galeri (krem)
├── frame_scrap.jpg    # Bingkai galeri (scrapbook)
├── ov_cream_top.png   # Lapisan transparan untuk memasang foto di bingkai
├── ov_cream_bottom.png
├── ov_scrap.png
├── letter_bg.jpg      # Latar kertas surat
└── secret_bg.jpg      # Latar layar pesan rahasia
```

## 🚀 Menjalankan di Desktop

1. Pastikan Python 3.9 atau lebih baru sudah terpasang.
2. Pasang Kivy:
   ```bash
   pip install kivy==2.3.0
   ```
3. Masuk ke folder proyek lalu jalankan:
   ```bash
   python main.py
   ```

## 📱 Membangun APK Android

Build dilakukan di Linux (Ubuntu disarankan). Di Windows, gunakan WSL.

1. Pasang Buildozer:
   ```bash
   pip install --user buildozer cython
   ```
2. Dari folder proyek, jalankan:
   ```bash
   buildozer -v android debug
   ```
3. APK hasil build ada di folder `bin/`. Pasang di HP Android.

Konfigurasi penting ada di `buildozer.spec`:

| Pengaturan | Nilai |
|---|---|
| `title` | Dear Azzahra |
| `package.name` | dearazzahra |
| `package.domain` | org.iki |
| `android.minapi` | 21 |
| `android.api` | 33 |
| `android.archs` | arm64-v8a, armeabi-v7a |

## ✏️ Mengubah Isi Surat

Semua teks bisa diubah langsung di `main.py`:

- `TITLE` dan `SUBTITLE`: judul dan subjudul aplikasi
- `QUOTE`: kutipan di splash screen
- `LETTER_TEXT`: isi surat utama
- `SECRET_TEXT`: isi pesan rahasia

Untuk mengganti foto, ganti file `couple1.jpg`, `couple2.jpg`, atau `couple3.jpg` dengan foto kamu (nama file sama). Untuk mengganti musik, ganti `background.mp3`.

## 📄 Lisensi
*IKI KHAFI*
 https://github.com/hunters0245
Proyek ini dibuat untuk tujuan pribadi. Silakan tambahkan lisensi sesuai kebutuhan.

---

Dibuat dengan ❤️ oleh **Iki** untuk **Azzahra**.
