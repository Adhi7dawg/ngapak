import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ngapak  # noqa: E402

SCRIPT = str(ROOT / "ngapak.py")
EXAMPLES = ROOT / "examples"


def jalan(*args, stdin=""):
    return subprocess.run(
        [sys.executable, SCRIPT, *map(str, args)],
        input=stdin,
        capture_output=True,
        text=True,
    )


class TestTranslate(unittest.TestCase):
    def test_keyword_dasar(self):
        hasil = ngapak.translate("nek bener:\n    tampilna(1)\n")
        self.assertIn("if True:", hasil)
        self.assertIn("print(1)", hasil)

    def test_string_dan_komentar_aman(self):
        kode = 'tampilna("nek bener")  # nek salah\n'
        hasil = ngapak.translate(kode)
        self.assertIn('"nek bener"', hasil)
        self.assertIn("# nek salah", hasil)

    def test_keyword_sintaks_baru(self):
        hasil = ngapak.translate("kelas A:\n    kosong\nx = laka\n")
        self.assertIn("class A:", hasil)
        self.assertIn("x = None", hasil)

    def test_semua_keyword_valid_python(self):
        for target in ngapak.KEYWORDS.values():
            self.assertTrue(target.isidentifier(), target)


class TestConfig(unittest.TestCase):
    def buat(self, isi):
        folder = Path(tempfile.mkdtemp())
        (folder / ngapak.CONFIG_NAME).write_text(
            isi if isinstance(isi, str) else json.dumps(isi),
            encoding="utf-8",
        )
        return folder

    def test_stdlib_opsional(self):
        mati, _ = ngapak.load_config(start=self.buat({}))
        hidup, _ = ngapak.load_config(start=self.buat({"stdlib": True}))
        self.assertNotIn("urutna", ngapak.build_keywords(mati))
        self.assertIn("urutna", ngapak.build_keywords(hidup))

    def test_keyword_kustom_dan_hapus(self):
        config, _ = ngapak.load_config(start=self.buat({
            "keywords": {"cetak": "print"},
            "remove_keywords": ["tampilna"],
        }))
        kata = ngapak.build_keywords(config)
        self.assertEqual(kata["cetak"], "print")
        self.assertNotIn("tampilna", kata)

    def test_config_rusak(self):
        with self.assertRaises(ngapak.ConfigError):
            ngapak.load_config(start=self.buat("{rusak"))
        with self.assertRaises(ngapak.ConfigError):
            ngapak.load_config(start=self.buat({"keywords": {"x": "1bad"}}))
        with self.assertRaises(ngapak.ConfigError):
            ngapak.load_config(start=self.buat({"stdlib": "ya"}))


class TestCLI(unittest.TestCase):
    def test_version(self):
        r = jalan("version")
        self.assertEqual(r.returncode, 0)
        self.assertIn(ngapak.VERSION, r.stdout)

    def test_hello(self):
        r = jalan("run", EXAMPLES / "hello.ngpk", stdin="Budi\n")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Halo, Budi", r.stdout)

    def test_kalkulator(self):
        r = jalan("run", EXAMPLES / "kalkulator.ngpk", stdin="6\n*\n7\n")
        self.assertIn("Hasil: 42.0", r.stdout)

    def test_kalkulator_bagi_nol(self):
        r = jalan("run", EXAMPLES / "kalkulator.ngpk", stdin="6\n/\n0\n")
        self.assertIn("Ora kena dibagi nol", r.stdout)

    def test_biodata(self):
        r = jalan("run", EXAMPLES / "biodata.ngpk", stdin="Ani\n20\n")
        self.assertIn("Status: dewasa", r.stdout)

    def test_fibonacci(self):
        r = jalan("run", EXAMPLES / "fibonacci.ngpk")
        self.assertEqual(
            r.stdout.split(), "0 1 1 2 3 5 8 13 21 34".split()
        )

    def test_sintaks_demo(self):
        r = jalan("run", EXAMPLES / "sintaks_demo" / "demo.ngpk")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Halo, aku Mimi", r.stdout)
        self.assertIn("beres", r.stdout)

    def test_stdlib_demo(self):
        r = jalan("run", EXAMPLES / "stdlib_demo" / "demo.ngpk")
        self.assertIn("[1, 2, 5, 9]", r.stdout)

    def test_impor_modul_ngpk(self):
        r = jalan("run", EXAMPLES / "modul_demo" / "utama.ngpk")
        self.assertEqual(r.stdout.strip(), "5")

    def test_error_exit_code(self):
        r = jalan("run", EXAMPLES / "salah.ngpk")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[Ngapak Salah]", r.stdout)
        self.assertIn("Ora kena dibagi nol", r.stdout)

    def test_file_tidak_ada(self):
        r = jalan("run", EXAMPLES / "laka.ngpk")
        self.assertEqual(r.returncode, 1)

    def test_translate(self):
        folder = Path(tempfile.mkdtemp())
        keluar = folder / "hasil.py"
        r = jalan("translate", EXAMPLES / "fibonacci.ngpk", "-o", keluar)
        self.assertEqual(r.returncode, 0)
        self.assertIn("def fib(n):", keluar.read_text(encoding="utf-8"))

    def test_error_di_program_user_bukan_salah_file(self):
        folder = Path(tempfile.mkdtemp())
        program = folder / "f.ngpk"
        program.write_text('f = open("gaada.txt")\n', encoding="utf-8")
        r = jalan("run", program)
        self.assertIn("File ora ketemu", r.stdout)
        self.assertIn("Baris    : 1", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
