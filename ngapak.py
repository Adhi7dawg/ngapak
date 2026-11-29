import sys
import io
import os
import json
import traceback
import tokenize
import argparse
import importlib.abc
import importlib.util
from pathlib import Path

VERSION = "1.0.0"
SOURCE_EXT = ".ngpk"
CONFIG_NAME = "ngapak.json"

KEYWORDS = {
    # Output & Input
    "tampilna": "print",
    "lebokna": "input",

    # Conditions
    "nek": "if",
    "liyane": "else",
    "utawa_yen": "elif",

    # Operators
    "lan": "and",
    "utawa": "or",
    "ora": "not",

    # Boolean
    "bener": "True",
    "salah": "False",

    # Functions
    "fungsi": "def",
    "balekno": "return",

    # Loops
    "nggo": "for",
    "selama": "while",
    "ing": "in",
    "wis": "break",
    "terus": "continue",
    "rentang": "range",

    # Exception Handling
    "jajal": "try",
    "kecuali": "except",
    "akhire": "finally",
    "terbit": "raise",

    # Classes & Context
    "kelas": "class",
    "karo": "with",
    "laka": "None",

    # Modules
    "impor": "import",
    "kang": "from",
    "sebage": "as",

    # Data Types
    "bunder": "int",
    "desimal": "float",
    "teks": "str",
    "jinis": "type",

    # Utilities
    "dawa": "len",
    "ganti": "replace",
    "kosong": "pass",
}

# STANDARD LIBRARY TAMBAHAN (v0.9)
# Nama-nama di bawah ini USULAN SEMENTARA, bukan kosakata final.
# Aktif hanya jika ngapak.json berisi "stdlib": true.
STDLIB_KEYWORDS = {
    # Fungsi bawaan
    "urutna": "sorted",
    "paling_gedhe": "max",
    "paling_cilik": "min",
    "jumlah": "sum",
    "mutlak": "abs",
    "bulatna": "round",
    "bukak": "open",

    # Tipe data
    "daftar": "list",
    "kamus": "dict",
    "himpunan": "set",

    # Metode umum
    "tambah": "append",
    "pisah": "split",
    "gabung": "join",

    # Modul standar Python
    "matematika": "math",
    "acak": "random",
    "wektu": "time",
}

# PESAN NGAPAK (v0.9.2)
# Semua teks yang tampil ke pengguna ada di sini. Edit langsung di file
# ini, atau timpa lewat "messages" di ngapak.json. Teks ini DRAF: cek dan
# betulkan sesuai Ngapak yang kamu pakai.
MESSAGES = {
    # Umum
    "file_not_found": "Salah: File-e ora ketemu!",
    "file_error": "Salah file: {detail}",
    "same_output": "Salah: File output ora kena padha karo file sumber!",
    "translate_ok": "Terjemahan beres!",
    "lbl_ngapak_file": "File Ngapak",
    "lbl_python_file": "File Python",
    "syntax_invalid": "Salah: Sintaks Ngapak ora bener!",
    "detail_line": "Detail: {detail}",

    # Tampilan error program
    "err_header": "[Ngapak Salah]",
    "err_stop": "[Ngapak] Program mandeg.",
    "traceback_title": "--- Traceback Python ---",
    "lbl_file": "File",
    "lbl_module": "Modul",
    "lbl_line": "Baris",
    "lbl_error": "Salahe",
    "lbl_detail": "Detail",
    "lbl_code": "Kode",

    # Nama jenis kesalahan (err_<NamaErrorPython>)
    "err_SyntaxError": "Sintaks ora bener",
    "err_IndentationError": "Indentasi ora bener",
    "err_NameError": "Jeneng ora dikenal",
    "err_TypeError": "Tipe data ora cocog",
    "err_ValueError": "Nilai ora bener",
    "err_ZeroDivisionError": "Ora kena dibagi nol",
    "err_IndexError": "Nomer urutan ora ana",
    "err_KeyError": "Kunci ora ketemu",
    "err_AttributeError": "Atribut ora ana",
    "err_FileNotFoundError": "File ora ketemu",
    "err_ImportError": "Modul ora ketemu",
    "err_RecursionError": "Fungsi muter terus (rekursi kakehan)",
    "err_EOFError": "Input ora ana",

    # Konfigurasi
    "config_error": "Salah konfigurasi: {detail}",
    "config_missing": "File konfigurasi ora ketemu: {path}",
    "config_json": "JSON ora bener nang {path} (baris {line}, kolom {col}): {detail}",
    "config_read": "Ora bisa maca {path}: {detail}",
    "config_object": "{path}: isi file kudu objek JSON ({{...}})",
    "cfg_keywords_obj": "'keywords' kudu objek, contone {{\"kata\": \"print\"}}",
    "cfg_keyword_name": "keyword '{name}' ora bener (kudu jeneng identifier)",
    "cfg_keyword_target": "padanan Python kanggo '{name}' ora bener: {target}",
    "cfg_remove": "'remove_keywords' kudu daftar teks",
    "cfg_stdlib": "'stdlib' kudu true utawa false",
    "cfg_traceback": "'show_traceback' kudu true utawa false",
    "cfg_output_dir": "'output_dir' kudu teks utawa null",
    "cfg_messages": "'messages' kudu objek teks",
    "warn_option": "Awas: opsi '{name}' ora dikenal ({path})",
    "warn_message": "Awas: pesan '{name}' ora dikenal ({path})",

    # Perintah init / config / keywords
    "init_exists": "Salah: {name} wis ana!",
    "init_ok": "{name} wis digawe: {path}",
    "cfg_title": "Konfigurasi Ngapak",
    "cfg_file": "File config",
    "cfg_none": "(laka, nganggo bawaan)",
    "cfg_extra": "keyword tambahan",
    "cfg_total": "Total keyword aktif: {n}",
    "kw_title": "Keyword sing aktif:",
    "kw_total": "Total: {n}",
    "kw_stdlib_off": "Stdlib tambahan mati. Aktifna nganggo \"stdlib\": true",
    "version_text": "Interpreter Ngapak v{version}",

    # Bantuan CLI
    "cli_desc": "Interpreter Basa Pemrograman Ngapak",
    "cli_command_meta": "perintah",
    "cli_run": "Jalanna program Ngapak ({ext})",
    "cli_version": "Tampilna versi Ngapak",
    "cli_help": "Tampilna bantuan",
    "cli_translate": "Terjemahna program Ngapak dadi Python",
    "cli_init": "Gawe {name} nang folder kiye",
    "cli_config": "Tampilna konfigurasi sing aktif",
    "cli_keywords": "Tampilna kabeh keyword sing aktif",
    "cli_arg_file": "File program Ngapak",
    "cli_arg_output": "Jeneng file output",
    "cli_arg_config": "Path {name} (bawaan: dicari otomatis)",
    "cli_arg_find": "File/folder kanggo golet config (bawaan: folder kiye)",
    "usage_prefix": "Cara nganggo: ",
    "group_positional": "Argumen",
    "group_options": "Opsi",
    "opt_help": "Tampilna bantuan kiye terus metu",
    "arg_error": "Salah argumen",
}

_active_messages = {}


def set_messages(overrides):
    _active_messages.clear()
    _active_messages.update(overrides or {})


def msg(key, **values):
    text = _active_messages.get(key, MESSAGES[key])

    try:
        return text.format(**values)
    except (KeyError, IndexError, ValueError):
        return text


# KONFIGURASI (v0.8)
DEFAULT_CONFIG = {
    "stdlib": False,          # aktifkan STDLIB_KEYWORDS (v0.9)
    "keywords": {},           # keyword tambahan / penimpa: {"kata": "python"}
    "remove_keywords": [],    # keyword bawaan yang ingin dimatikan
    "show_traceback": False,  # tampilkan traceback Python lengkap saat error
    "output_dir": None,       # folder hasil `translate` (relatif ke ngapak.json)
    "messages": {},           # timpa teks pesan: {"kunci": "teks baru"}
}


class ConfigError(Exception):
    pass


def find_config(start):
    """Cari ngapak.json dari folder `start` naik ke folder induk."""
    current = Path(start).resolve()

    if current.is_file():
        current = current.parent

    for folder in [current, *current.parents]:
        candidate = folder / CONFIG_NAME

        if candidate.is_file():
            return candidate

    return None


def validate_config(data, path):
    if not isinstance(data, dict):
        raise ConfigError(msg("config_object", path=path))

    for key in data:
        if key not in DEFAULT_CONFIG:
            print(msg("warn_option", name=key, path=path))

    keywords = data.get("keywords", {})
    if not isinstance(keywords, dict):
        raise ConfigError(msg("cfg_keywords_obj"))

    for name, target in keywords.items():
        if not isinstance(name, str) or not name.isidentifier():
            raise ConfigError(msg("cfg_keyword_name", name=name))
        if not isinstance(target, str) or not target.isidentifier():
            raise ConfigError(
                msg("cfg_keyword_target", name=name, target=repr(target))
            )

    removed = data.get("remove_keywords", [])
    if not isinstance(removed, list) or not all(
        isinstance(item, str) for item in removed
    ):
        raise ConfigError(msg("cfg_remove"))

    if not isinstance(data.get("stdlib", False), bool):
        raise ConfigError(msg("cfg_stdlib"))

    if not isinstance(data.get("show_traceback", False), bool):
        raise ConfigError(msg("cfg_traceback"))

    output_dir = data.get("output_dir")
    if output_dir is not None and not isinstance(output_dir, str):
        raise ConfigError(msg("cfg_output_dir"))

    messages = data.get("messages", {})
    if not isinstance(messages, dict) or not all(
        isinstance(k, str) and isinstance(v, str)
        for k, v in messages.items()
    ):
        raise ConfigError(msg("cfg_messages"))

    for name in messages:
        if name not in MESSAGES:
            print(msg("warn_message", name=name, path=path))


def load_config(config_path=None, start="."):
    """Mengembalikan (config, path_config_atau_None)."""
    config = {
        "stdlib": False,
        "keywords": {},
        "remove_keywords": [],
        "show_traceback": False,
        "output_dir": None,
        "messages": {},
    }

    if config_path:
        path = Path(config_path)
        if not path.is_file():
            raise ConfigError(msg("config_missing", path=path))
    else:
        path = find_config(start)

    if path is None:
        return config, None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ConfigError(
            msg(
                "config_json",
                path=path,
                line=error.lineno,
                col=error.colno,
                detail=error.msg,
            )
        )
    except OSError as error:
        raise ConfigError(msg("config_read", path=path, detail=error))

    validate_config(data, path)
    config.update(data)

    return config, path


def build_keywords(config):
    keywords = dict(KEYWORDS)

    if config.get("stdlib"):
        keywords.update(STDLIB_KEYWORDS)

    for name in config["remove_keywords"]:
        keywords.pop(name, None)

    keywords.update(config["keywords"])

    return keywords


# TRANSLATOR
def translate(code, keywords=None):
    if keywords is None:
        keywords = KEYWORDS

    tokens = tokenize.generate_tokens(
        io.StringIO(code).readline
    )

    translated = []

    for token in tokens:
        if token.type == tokenize.NAME:
            replacement = keywords.get(token.string)

            if replacement:
                token = token._replace(string=replacement)

        translated.append(token)

    return tokenize.untokenize(translated)


# FILE TRANSLATOR
def translate_file(filename, output=None, config=None,
                   config_path=None, keywords=None):
    source_path = Path(filename)

    if not source_path.is_file():
        print(msg("file_not_found"))
        return 1

    try:
        source = source_path.read_text(encoding="utf-8")
        python_code = translate(source, keywords)

        # Validate generated Python code
        compile(python_code, str(source_path), "exec")

        if output:
            output_path = Path(output)
        elif config and config.get("output_dir"):
            base = config_path.parent if config_path else Path.cwd()
            out_dir = Path(config["output_dir"])

            if not out_dir.is_absolute():
                out_dir = base / out_dir

            out_dir.mkdir(parents=True, exist_ok=True)
            output_path = out_dir / source_path.with_suffix(".py").name
        else:
            output_path = source_path.with_suffix(".py")

        if output_path.resolve() == source_path.resolve():
            print(msg("same_output"))
            return 1

        output_path.write_text(
            python_code,
            encoding="utf-8"
        )

        print(msg("translate_ok"))
        print(f"{msg('lbl_ngapak_file')} : {source_path}")
        print(f"{msg('lbl_python_file')} : {output_path}")

        return 0

    except (SyntaxError, tokenize.TokenError) as error:
        print(msg("syntax_invalid"))
        print(msg("detail_line", detail=error))
        return 1

    except OSError as error:
        print(msg("file_error", detail=error))
        return 1


# ERROR FORMATTER
def error_label(error):
    """Nama kesalahan dalam Ngapak (lewat hierarki kelas error)."""
    for cls in type(error).__mro__:
        key = "err_" + cls.__name__

        if key in MESSAGES:
            return msg(key)

    return type(error).__name__


def error_row(label_key, value):
    return f"{msg(label_key):<9}: {value}"


def format_error(error, filename, show_traceback=False):
    """Menampilkan error dengan format Ngapak."""

    print(f"\n{msg('err_header')}")
    print(error_row("lbl_file", filename))

    if isinstance(error, SyntaxError):
        if error.filename and error.filename != filename:
            print(error_row("lbl_module", error.filename))

        print(error_row("lbl_line", error.lineno))
        print(error_row("lbl_error", error_label(error)))
        print(error_row(
            "lbl_detail", f"{type(error).__name__}: {error.msg}"
        ))

        if error.text:
            print(error_row("lbl_code", error.text.strip()))

    else:
        tb = traceback.extract_tb(error.__traceback__)

        # Cari lokasi error dari file Ngapak
        for frame in reversed(tb):
            if (frame.filename == filename
                    or frame.filename.endswith(SOURCE_EXT)):
                if frame.filename != filename:
                    print(error_row("lbl_module", frame.filename))

                print(error_row("lbl_line", frame.lineno))
                break

        print(error_row("lbl_error", error_label(error)))
        print(error_row(
            "lbl_detail", f"{type(error).__name__}: {error}"
        ))

    if show_traceback:
        print(f"\n{msg('traceback_title')}")
        traceback.print_exception(
            type(error), error, error.__traceback__, file=sys.stdout
        )

    print(f"{msg('err_stop')}\n")


# IMPOR MODUL .ngpk (v0.9)
class NgapakLoader(importlib.abc.SourceLoader):
    def __init__(self, fullname, path, keywords):
        self.fullname = fullname
        self.path = path
        self.keywords = keywords

    def get_filename(self, fullname):
        return self.path

    def get_data(self, path):
        return Path(path).read_bytes()

    def source_to_code(self, data, path, *, _optimize=-1):
        source = data.decode("utf-8")
        translated = translate(source, self.keywords)
        return compile(translated, path, "exec")


class NgapakFinder(importlib.abc.MetaPathFinder):
    """Memungkinkan `impor nama` memuat file nama.ngpk."""

    def __init__(self, keywords=None):
        self.keywords = keywords

    def find_spec(self, fullname, path, target=None):
        name = fullname.rpartition(".")[2]
        search = path if path else sys.path

        for entry in search:
            candidate = Path(entry or ".") / (name + SOURCE_EXT)

            if candidate.is_file():
                loader = NgapakLoader(
                    fullname, str(candidate), self.keywords
                )
                return importlib.util.spec_from_file_location(
                    fullname, str(candidate), loader=loader
                )

        return None


# PROGRAM RUNNER
def run_file(filename, config=None, keywords=None):
    filename = os.path.abspath(filename)
    module_path = os.path.dirname(filename)
    show_tb = bool(config and config.get("show_traceback"))

    if not os.path.isfile(filename):
        print(msg("file_not_found"))
        return 1

    added_path = module_path not in sys.path

    if added_path:
        sys.path.insert(0, module_path)

    finder = NgapakFinder(keywords)
    sys.meta_path.append(finder)

    try:
        with open(filename, "r", encoding="utf-8") as file:
            source = file.read()

        translated = translate(source, keywords)

        exec(
            compile(translated, filename, "exec"),
            {"__name__": "__main__", "__file__": filename}
        )

        return 0

    except Exception as error:
        format_error(error, filename, show_tb)
        return 1

    finally:
        if finder in sys.meta_path:
            sys.meta_path.remove(finder)

        if added_path and module_path in sys.path:
            sys.path.remove(module_path)


# CONFIG COMMANDS
def init_config():
    path = Path.cwd() / CONFIG_NAME

    if path.exists():
        print(msg("init_exists", name=CONFIG_NAME))
        return 1

    path.write_text(
        json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    print(msg("init_ok", name=CONFIG_NAME, path=path))
    return 0


def show_config(config, config_path):
    print(msg("cfg_title"))
    print(f"{msg('cfg_file'):<16}: {config_path or msg('cfg_none')}")
    print(f"{'stdlib':<16}: {config['stdlib']}")
    print(f"{'show_traceback':<16}: {config['show_traceback']}")
    print(f"{'output_dir':<16}: {config['output_dir']}")
    print(f"{'remove_keywords':<16}: {config['remove_keywords'] or '-'}")
    print(f"{'messages':<16}: {len(config['messages'])}")

    custom = config["keywords"]
    if custom:
        print(f"{msg('cfg_extra')}:")
        for name, target in custom.items():
            print(f"  {name} -> {target}")
    else:
        print(f"{msg('cfg_extra')}: -")

    print(msg("cfg_total", n=len(build_keywords(config))))
    return 0


def list_keywords(config):
    keywords = build_keywords(config)

    print(msg("kw_title"))
    for name, target in keywords.items():
        print(f"  {name:<14} -> {target}")

    print(msg("kw_total", n=len(keywords)))

    if not config["stdlib"]:
        print(msg("kw_stdlib_off"))

    return 0


# CLI
class NgapakFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        if prefix is None:
            prefix = msg("usage_prefix")

        return super().add_usage(usage, actions, groups, prefix)


class NgapakParser(argparse.ArgumentParser):
    """ArgumentParser dengan judul dan pesan error berbahasa Ngapak."""

    def __init__(self, *args, **kwargs):
        kwargs["add_help"] = False
        kwargs["formatter_class"] = NgapakFormatter
        super().__init__(*args, **kwargs)

        self._positionals.title = msg("group_positional")
        self._optionals.title = msg("group_options")
        self.add_argument(
            "-h", "--help",
            action="help",
            help=msg("opt_help")
        )

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: {msg('arg_error')}: {message}\n")


def main():
    parser = NgapakParser(
        prog="ngapak",
        description=msg("cli_desc")
    )

    subparsers = parser.add_subparsers(
        dest="command",
        metavar=msg("cli_command_meta")
    )

    config_help = msg("cli_arg_config", name=CONFIG_NAME)

    # RUN
    run_parser = subparsers.add_parser(
        "run",
        help=msg("cli_run", ext=SOURCE_EXT)
    )
    run_parser.add_argument("file", help=msg("cli_arg_file"))
    run_parser.add_argument("-c", "--config", help=config_help)

    # VERSION
    subparsers.add_parser(
        "version",
        help=msg("cli_version")
    )

    # HELP
    subparsers.add_parser(
        "help",
        help=msg("cli_help")
    )

    # TRANSLATE
    translate_parser = subparsers.add_parser(
        "translate",
        help=msg("cli_translate")
    )
    translate_parser.add_argument("file", help=msg("cli_arg_file"))
    translate_parser.add_argument(
        "-o",
        "--output",
        help=msg("cli_arg_output")
    )
    translate_parser.add_argument("-c", "--config", help=config_help)

    # INIT
    subparsers.add_parser(
        "init",
        help=msg("cli_init", name=CONFIG_NAME)
    )

    # CONFIG
    config_parser = subparsers.add_parser(
        "config",
        help=msg("cli_config")
    )
    config_parser.add_argument(
        "file",
        nargs="?",
        default=".",
        help=msg("cli_arg_find")
    )
    config_parser.add_argument("-c", "--config", help=config_help)

    # KEYWORDS
    keywords_parser = subparsers.add_parser(
        "keywords",
        help=msg("cli_keywords")
    )
    keywords_parser.add_argument(
        "file",
        nargs="?",
        default=".",
        help=msg("cli_arg_find")
    )
    keywords_parser.add_argument("-c", "--config", help=config_help)

    args = parser.parse_args()

    if args.command == "version":
        print(msg("version_text", version=VERSION))
        return 0

    if args.command == "init":
        return init_config()

    if args.command in ("run", "translate", "config", "keywords"):
        try:
            config, config_path = load_config(
                args.config,
                start=args.file
            )
            keywords = build_keywords(config)
        except ConfigError as error:
            print(msg("config_error", detail=error))
            return 1

        set_messages(config["messages"])

        if args.command == "run":
            return run_file(args.file, config, keywords)

        if args.command == "translate":
            return translate_file(
                args.file,
                args.output,
                config,
                config_path,
                keywords
            )

        if args.command == "keywords":
            return list_keywords(config)

        return show_config(config, config_path)

    # "help" atau tanpa perintah
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
