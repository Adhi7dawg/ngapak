# Ngapak

Bahasa pemrograman kecil berbasis Python dengan kata kunci berbahasa Jawa/Ngapak.
Program `.ngpk` diterjemahkan ke Python lalu dijalankan. Versi: **1.0.0**
(sebelumnya bernama BasaPy).

## Contoh

```
fungsi fib(n):
    nek n < 2:
        balekno n
    balekno fib(n - 1) + fib(n - 2)

nggo i ing rentang(10):
    tampilna(fib(i))
```

## Pasang & jalankan

Kebutuhan: Python 3 (diuji di Python 3.12; kodenya hanya memakai pustaka standar dan fitur Python 3.8+).
Catatan: `pip install .` dan launcher `ngapak` belum diuji di Android; kalau gagal, pakai `python ngapak.py ...`.

**Tanpa pasang** (paling mudah, cocok di HP Android):

```
python ngapak.py run examples/hello.ngpk
```

**Perintah `ngapak` langsung** (Termux / Linux):

```
sh ./ngapak run examples/hello.ngpk       # launcher di folder ini (atau: chmod +x ngapak)
pip install .                             # atau pasang, lalu:
ngapak run examples/hello.ngpk
```

Alternatif: buat alias, misalnya
`alias ngapak='python /path/ke/ngapak.py'`.

## Perintah

| Perintah | Fungsi |
|---|---|
| `ngapak run <file>` | Jalankan program |
| `ngapak translate <file> [-o hasil.py]` | Terjemahkan ke Python |
| `ngapak version` | Tampilkan versi |
| `ngapak help` | Bantuan |
| `ngapak init` | Buat `ngapak.json` di folder saat ini |
| `ngapak config [file]` | Lihat konfigurasi aktif |
| `ngapak keywords [file]` | Lihat semua keyword aktif |

Ekstensi file: `.ngpk`. Perintah `run` dan `translate` menerima ekstensi apa pun
(file `.bpy` lama tetap bisa dijalankan).

## Keyword bawaan (35)

| Ngapak | Python |
|---|---|
| `tampilna` | `print` |
| `lebokna` | `input` |
| `nek` | `if` |
| `liyane` | `else` |
| `utawa_yen` | `elif` |
| `lan` | `and` |
| `utawa` | `or` |
| `ora` | `not` |
| `bener` | `True` |
| `salah` | `False` |
| `fungsi` | `def` |
| `balekno` | `return` |
| `nggo` | `for` |
| `selama` | `while` |
| `ing` | `in` |
| `wis` | `break` |
| `terus` | `continue` |
| `rentang` | `range` |
| `jajal` | `try` |
| `kecuali` | `except` |
| `akhire` | `finally` |
| `terbit` | `raise` |
| `kelas` | `class` |
| `karo` | `with` |
| `laka` | `None` |
| `impor` | `import` |
| `kang` | `from` |
| `sebage` | `as` |
| `bunder` | `int` |
| `desimal` | `float` |
| `teks` | `str` |
| `jinis` | `type` |
| `dawa` | `len` |
| `ganti` | `replace` |
| `kosong` | `pass` |

Semua kata di tabel di atas berlaku di mana pun muncul sebagai nama (kecuali di
dalam string dan komentar), termasuk nama variabel dan metode. Contoh: variabel
bernama `teks` akan menjadi `str`.

## Stdlib tambahan (opsional)

Aktif jika `ngapak.json` berisi `"stdlib": true`. **Nama-nama ini usulan
sementara**, bukan kosakata final; ganti lewat `keywords` / `remove_keywords`.

| Ngapak | Python |
|---|---|
| `urutna` | `sorted` |
| `paling_gedhe` | `max` |
| `paling_cilik` | `min` |
| `jumlah` | `sum` |
| `mutlak` | `abs` |
| `bulatna` | `round` |
| `bukak` | `open` |
| `daftar` | `list` |
| `kamus` | `dict` |
| `himpunan` | `set` |
| `tambah` | `append` |
| `pisah` | `split` |
| `gabung` | `join` |
| `matematika` | `math` |
| `acak` | `random` |
| `wektu` | `time` |

## Konfigurasi (`ngapak.json`)

Dicari otomatis dari folder program naik ke folder induk. Buat dengan
`ngapak init`.

```json
{
  "stdlib": false,
  "keywords": {"kata_baru": "python_padanan"},
  "remove_keywords": [],
  "show_traceback": false,
  "output_dir": null,
  "messages": {}
}
```

| Opsi | Fungsi |
|---|---|
| `stdlib` | Aktifkan stdlib tambahan |
| `keywords` | Tambah/timpa keyword |
| `remove_keywords` | Matikan keyword bawaan |
| `show_traceback` | Tampilkan traceback Python lengkap saat error |
| `output_dir` | Folder hasil `translate` (relatif ke `ngapak.json`) |
| `messages` | Timpa teks pesan, misalnya `{"err_stop": "Program wis mandheg."}` |

Daftar kunci pesan ada di `MESSAGES` dalam `ngapak.py`. Teks pesan
berbahasa Ngapak adalah draf; teks bantuan (`help`, `-h`) hanya bisa diubah
langsung di `MESSAGES`.

## Memecah program jadi beberapa file

`impor alat` memuat `alat.ngpk` (atau `alat.py`) dari folder yang sama. Lihat
`examples/modul_demo/`.

## Pesan error

```
[Ngapak Salah]
File     : /.../salah.ngpk
Baris    : 2
Salahe   : Ora kena dibagi nol
Detail   : ZeroDivisionError: division by zero
[Ngapak] Program mandeg.
```

Program yang gagal mengembalikan exit code 1.

## Batasan yang perlu diketahui

- **Keamanan:** `run` menjalankan kode dengan `exec`. Jangan jalankan file
  `.ngpk` dari sumber yang tidak dipercaya.
- Belum ada padanan Ngapak untuk: `is`, `lambda`, `global`, `del`, `yield`,
  `assert`, `async`, `await`. Sementara bisa ditambah lewat `keywords`.
- Bahasa ini hanya penerjemah kata kunci; semantik dan pesan error asli tetap
  dari Python (bagian `Detail` pada pesan error).
- Nomor baris pada error mengikuti file `.ngpk` (terjemahan menjaga posisi baris).

## Struktur proyek

```
ngapak.py        interpreter / CLI
LICENSE          lisensi MIT
ngapak           launcher (sh)
pyproject.toml   untuk `pip install .`
examples/        contoh program
tests/           tes otomatis
```

## Menjalankan tes

```
python tests/test_ngapak.py
```

## Lisensi

MIT. Lihat file `LICENSE`.
