# Riwayat versi

## 1.0.0
- Lisensi MIT.
- Rilis resmi: README, contoh program, tes otomatis, launcher `ngapak`, `pyproject.toml`.

## 0.9.2
- Pesan error, bantuan CLI, dan label berbahasa Ngapak (draf), bisa ditimpa lewat `messages`.
- Nama jenis kesalahan Python diterjemahkan (13 jenis).
- Perbaikan: error `FileNotFoundError` dari program pengguna tidak lagi tampil sebagai "file program tidak ada".

## 0.9.1
- Keyword baru: `kelas`, `kang`, `sebage`, `karo`, `laka`, `akhire`, `terbit`.

## 0.9
- `impor` file `.ngpk` lain.
- Stdlib tambahan opsional (`"stdlib": true`) dan perintah `keywords`.

## 0.8
- Sistem konfigurasi `ngapak.json` (`keywords`, `remove_keywords`, `show_traceback`, `output_dir`), perintah `init` dan `config`.

## 0.7.1
- Ganti nama BasaPy menjadi Ngapak, ekstensi `.ngpk`, subcommand `help`, exit code error = 1.

## 0.1 - 0.7 (BasaPy)
- Translator dasar, berbasis token, input & tipe data, fungsi & loop, CLI, modul, Friendly Error System.
