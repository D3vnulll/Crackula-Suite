"""Crackula Community offline installer. Run with python3 on a trusted local ZIP."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import zipfile

CATALOG = {
    "crypt": "The Crypt          Dashboard for loaded Community plugins",
    "faces": "Face Studio        15 themes, native expressions and gallery",
    "pet": "Cyber Tamagotchi   17 pets, training and six rooms",
    "clock": "Clock              Calendar, time and screen widget",
    "health": "Vitals             Temperature, memory, storage and uptime",
    "battery": "PiSugar            Read-only local battery status",
    "flatline": "Flatline           Backup and restore-test reminders",
    "pager": "Paper Pager        Local alerts and incident history",
    "psv": "PSV history        Read-only session summaries",
    "comic": "Crypt Comic        Three-panel strips with PNG download",
    "drop": "Dead Drop          Expiring notes and text files",
    "night_watch": "Night Watch        Local events, challenges and discussions",
    "cartridges": "Cursed Cartridges  Data-only presets and memory game",
    "layout": "Display Layout     Drag widgets and save per-mode positions",
    "ai": "AUTO / AI Control  Read-only mode and configuration status",
}
# Only an exact Community 1.0 file may be upgraded in place.
LEGACY_FILES = {
    "crackula_battery.py": "4b1d30782cfb941dfb72ed2b2105892f464d1630f94c0e6ad331fbfa651ff440",
    "crackula_clock.py": "cc114551f1786647520de67b3d60ea44422e180653c2a2e623d3b0047547b94c",
    "crackula_crypt.py": "e31c4906e3eed6315f022c24fbf852a3075dc2c998ac4a7198deed1402f66c51",
    "crackula_faces.py": "ed87a2b82b0f4555dbdaa403aac37478bf88573e937d681e8b3768c61e6bff2d",
    "crackula_flatline.py": "11f9e1a475ecd193d8473065628b6e52da5017b4832c8c96135f77aed3487965",
    "crackula_health.py": "3ad545993167d9f75ee7f40ec58f3abe05d6ef0aaa12dfc1a2eff58737b67195",
    "crackula_pet.py": "1ce2dc09e7eff8697514d440b67d232a9e77b9ccb9b6e7b9315f89e576313ea4"
}
DOCS = ["__main__.py", "SETUP.md", "CONTENTS.md", "COPYING.txt"]
DEFAULT = "/usr/local/share/pwnagotchi/custom-plugins"
CONFIG = "/etc/pwnagotchi/config.toml"
HISTORY = "/var/lib/crackula-community/changes"


class Stop(Exception):
    """Report a safe error without printing data from the destination config."""


def digest(b):
    return hashlib.sha256(b).hexdigest()


def files_for(key):
    base = "payload/crackula_" + key
    return [base + ".py"] + ([base + ".json.gz"] if key in ("faces", "pet") else [])


def members(choices):
    return DOCS + [name for key in choices for name in files_for(key)]


def read_package(path):
    # Reject unexpected files, duplicates and partial selections. No extractall.
    with zipfile.ZipFile(str(path)) as z:
        if sum(x.file_size for x in z.infolist()) > 6 * 1024 * 1024:
            raise Stop("Package is too large.")
        index = json.loads(z.read("manifest.json"))
        keys = [k for k in CATALOG if k in index["selection"]]
        expected = members(keys)
        if not keys or index["selection"] != keys or index["version"] != "1.1.0":
            raise Stop("Unknown package version or selection.")
        if sorted(z.namelist()) != sorted(expected + ["manifest.json"]) or sorted(index["sha256"]) != sorted(expected):
            raise Stop("Unexpected or missing package files.")
        data = {n: z.read(n) for n in expected}
        for name, raw in data.items():
            if digest(raw) != index["sha256"][name]:
                raise Stop("Checksum failed for " + name)
            if name.endswith(".py"):
                compile(raw, name, "exec")
        return keys, data


def write_package(path, choices, data):
    # Rebuild from approved archive members only. No local folders or settings are added.
    if path.suffix.lower() != ".zip":
        raise Stop("Use an output filename ending in .zip.")
    selection = {n: data[n] for n in members(choices)}
    index = dict(version="1.1.0", selection=choices, sha256={k: digest(v) for k, v in selection.items()})
    selection["manifest.json"] = (json.dumps(index, indent=2, sort_keys=True) + "\n").encode()
    with zipfile.ZipFile(str(path), "x") as archive:
        for name, raw in selection.items():
            entry = zipfile.ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, raw, compress_type=zipfile.ZIP_DEFLATED)
    read_package(path)
    print("Created", path, "\nSHA256", digest(path.read_bytes()))


def show(keys):
    for i, key in enumerate(keys, 1):
        print("%d   %-10s %s" % (i, key, CATALOG[key]))


def choose(keys, args):
    if args.all:
        return keys
    answer = args.only
    if answer is None:
        show(keys)
        answer = input("\nChoose numbers or names separated by commas, or all [Enter cancels] > ").strip()
        if answer.lower() == "all":
            return keys
        if not answer:
            raise Stop("Cancelled.")
    chosen = set()
    for item in re.split(r"[\s,]+", answer.strip().lower()):
        if item.isdigit() and 1 <= int(item) <= len(keys):
            item = keys[int(item)-1]
        if item not in keys:
            raise Stop("Selection unavailable. Use --list to check this ZIP.")
        chosen.add(item)
    return [k for k in keys if k in chosen]


def parse(raw):
    # Use the image's existing TOML reader. Never print parser exceptions with private lines.
    try:
        try:
            import tomllib as parser
        except ImportError:
            try:
                import tomli as parser
            except ImportError:
                import toml as parser
    except ImportError:
        raise Stop("Use a Python environment with tomllib, tomli or toml. See SETUP.md.")
    try:
        return parser.loads(raw.decode("utf-8"))
    except Exception:
        raise Stop("Cannot parse config.toml. Check its syntax and UTF-8 encoding.")


def plugin_dir(value):
    directory = (value or DEFAULT)
    if not isinstance(directory, str) or not re.fullmatch(r"/[A-Za-z0-9_./-]+", directory):
        raise Stop("Invalid custom plugin directory. See SETUP.md.")
    parts = PurePosixPath(directory)
    if ".." in parts.parts or not str(parts).startswith(("/etc/pwnagotchi/", "/usr/local/share/pwnagotchi/", "/opt/pwnagotchi/")):
        raise Stop("Use a dedicated plugin directory under a supported Pwnagotchi path.")
    return str(parts)


def configure(raw, choices):
    before = parse(raw)
    expected = copy.deepcopy(before)
    main = expected.setdefault("main", {})
    if not isinstance(main, dict) or not isinstance(main.setdefault("plugins", {}), dict):
        raise Stop("Expected normal main and main.plugins tables.")
    plugins = main["plugins"]
    current = main.get("custom_plugins")
    if current is not None and not isinstance(current, str):
        raise Stop("Expected a text custom_plugins setting.")
    folder = plugin_dir(current)
    text = raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    if not current:
        main["custom_plugins"] = folder
        setting = "custom_plugins = " + json.dumps(folder)
        if current == "":
            # Limit replacement to one plain empty string. A second parse checks its scope.
            text, count = re.subn(r'''(?m)^([ \t]*(?:main\.)?custom_plugins[ \t]*=[ \t]*)(?:""|'')(?=[ \t]*(?:#.*)?\r?$)''',
                                  lambda m: m.group(1) + json.dumps(folder), text)
            if count != 1:
                raise Stop("Set main.custom_plugins explicitly and retry.")
        else:
            header = re.search(r"(?m)^[ \t]*\[[ \t]*main[ \t]*\][ \t]*(?:#.*)?(?=\r?$)", text)
            if header:
                pos = header.end()
                if text[pos-1:pos] == "\r":
                    pos -= 1
                text = text[:pos] + nl + setting + text[pos:]
            else:
                text = "main." + setting + nl + text
    if "faces" in choices and any(isinstance(plugins.get(n), dict) and plugins[n].get("enabled")
                                  for n in ("crackula_suite", "cyber_tamagotchi")):
        raise Stop("Another Crackula renderer is active. Omit faces or disable the other renderer first.")
    additions = []
    for key in choices:
        name = "crackula_" + key
        if name in plugins:
            old = plugins[name]
            if not isinstance(old, dict) or old.get("enabled") is not True:
                raise Stop(name + " already has settings. Review them before enabling it.")
            continue
        options = {"enabled": True}
        if key == "faces":
            options["theme"] = "crackula"
        if key == "clock":
            old = plugins.get("clock", {})
            options["display"] = not (isinstance(old, dict) and old.get("enabled") is True)
        plugins[name] = options
        additions.append("[main.plugins." + name + "]")
        additions.extend(k + " = " + json.dumps(v) for k, v in options.items())
        additions.append("")
    if additions:
        text += nl + "# Crackula Community" + nl + nl.join(additions)
    result = text.encode("utf-8")
    if parse(result) != expected:
        raise Stop("Configuration check failed. No settings have been written.")
    return folder, result


def safe(root, absolute):
    # Every writable location is derived from a fixed path or the checked plugin directory.
    p = root
    for part in PurePosixPath(absolute).parts[1:]:
        p = p / part
        if p.is_symlink():
            raise Stop("Refusing a symbolic link at " + str(p))
    return p


def check_file(p):
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise Stop("Expected a regular file at " + str(p))


def atomic(path, content, new=False):
    # Create files in their destination directory. Publish new plugins without overwriting.
    check_file(path)
    original = None if new else path.stat()
    fd, temporary = tempfile.mkstemp(prefix=".community-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            if original and hasattr(os, "fchown"):
                os.fchown(stream.fileno(), original.st_uid, original.st_gid)
            mode = stat.S_IMODE(original.st_mode) if original else 0o644
            if hasattr(os, "fchmod"):
                os.fchmod(stream.fileno(), mode)
            os.fsync(stream.fileno())
        if new:
            os.link(temporary, str(path))
        else:
            os.replace(temporary, str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def private_journal(root):
    history = safe(root, HISTORY)
    history.mkdir(parents=True, mode=0o700, exist_ok=True)
    if hasattr(os, "geteuid") and (history.stat().st_uid != os.geteuid() or history.stat().st_mode & 0o077):
        raise Stop("The changes directory must be private and owned by the installer user.")
    # Monotonic sequence numbers work even if a Pi has no accurate clock at boot.
    number = 1 + max([int(p.name) for p in history.iterdir() if p.name.isdigit()] or [0])
    entry = history / ("%08d" % number)
    entry.mkdir(mode=0o700)
    return entry


def deploy(root, choices, data, dry):
    conf = safe(root, CONFIG)
    check_file(conf)
    if not conf.is_file():
        raise Stop("No /etc/pwnagotchi/config.toml. Run on a configured receiving Pi.")
    raw = conf.read_bytes()
    folder, edited = configure(raw, choices)
    target = safe(root, folder)
    if target.exists() and not target.is_dir():
        raise Stop("Configured plugin path is not a directory.")
    pending = {}
    prior = {}
    for key in choices:
        for member in files_for(key):
            p = target / PurePosixPath(member).name
            check_file(p)
            if p.exists():
                original = p.read_bytes()
                if original == data[member]:
                    continue
                if digest(original) != LEGACY_FILES.get(p.name):
                    raise Stop("Existing file differs. Nothing overwritten at " + str(p))
                prior[p] = original
            pending[p] = data[member]
    print("Selection:", ", ".join(choices), "\nDestination:", target)
    print("New files:", len(pending)-len(prior), "| Upgrades:", len(prior),
          "| Config update:", "yes" if raw != edited else "no")
    if dry or (not pending and raw == edited):
        print("No changes made.")
        return
    entry = private_journal(root)
    journal = dict(directory=folder, before=digest(raw), after=digest(edited),
                   created={p.name: digest(b) for p, b in pending.items() if p not in prior},
                   upgraded={p.name: digest(pending[p]) for p in prior})
    for path, content in prior.items():
        (entry / (path.name + ".previous")).write_bytes(content)
    # The directory and backup stay private on this Pi and never enter a custom ZIP.
    with (entry / "before.toml").open("xb") as f:
        os.chmod(str(entry / "before.toml"), 0o600)
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    (entry / "record.json").write_text(json.dumps(journal, indent=2), encoding="utf-8")
    created = []
    try:
        target.mkdir(parents=True, exist_ok=True)
        for p, b in sorted(pending.items(), key=lambda pair: pair[0].suffix == ".py"):
            if p in prior and (p.is_symlink() or p.read_bytes() != prior[p]):
                raise Stop("A plugin changed while updating.")
            atomic(p, b, new=p not in prior)
            created.append(p)
        if conf.read_bytes() != raw:
            raise Stop("Configuration changed during install. Please retry.")
        if edited != raw:
            atomic(conf, edited)
        (entry / "complete").touch()
    except BaseException:
        if edited != raw and conf.read_bytes() == edited:
            atomic(conf, raw)
        for p in reversed(created):
            if p.is_file() and not p.is_symlink() and p.read_bytes() == pending[p]:
                if p in prior:
                    atomic(p, prior[p])
                else:
                    p.unlink()
        raise
    print("Installed. Private recovery directory:", entry)
    print("Restart Pwnagotchi when ready. Open Plugins in the device web interface.")


def undo(root, dry):
    history = safe(root, HISTORY)
    if not history.is_dir():
        raise Stop("No Community installation to undo.")
    valid = [p for p in history.iterdir() if p.name.isdigit() and not p.is_symlink()
             and (p / "complete").is_file() and not (p / "undone").exists()]
    if not valid:
        raise Stop("No Community installation to undo.")
    entry = max(valid, key=lambda p: int(p.name))
    journal = json.loads((entry / "record.json").read_bytes())
    original = (entry / "before.toml").read_bytes()
    conf = safe(root, CONFIG)
    folder = plugin_dir(journal["directory"])
    if digest(original) != journal["before"] or digest(conf.read_bytes()) not in (journal["after"],journal["before"]):
        raise Stop("Config has changed or backup is damaged. Review " + str(entry) + " manually.")
    allowed = {PurePosixPath(n).name for k in CATALOG for n in files_for(k)}
    paths = []
    for name, checksum in journal["created"].items():
        if name not in allowed:
            raise Stop("Unexpected recovery file.")
        path = safe(root, folder + "/" + name)
        check_file(path)
        if path.exists():
            if digest(path.read_bytes()) != checksum:
                raise Stop("Modified plugin file. Undo cancelled at " + str(path))
            paths.append(path)
    restore = {}
    for name, checksum in journal.get("upgraded", {}).items():
        if name not in LEGACY_FILES or name in journal["created"]:
            raise Stop("Unexpected upgrade record.")
        path = safe(root, folder + "/" + name)
        prior = (entry / (name + ".previous")).read_bytes()
        if digest(prior) != LEGACY_FILES[name] or digest(path.read_bytes()) not in (checksum, LEGACY_FILES[name]):
            raise Stop("Plugin or recovery copy changed. Undo cancelled.")
        restore[path] = prior
    print("Undo installation", entry.name, "| Files to remove:", len(paths), "| Restore:", len(restore))
    if dry:
        print("No changes made.")
        return
    if conf.read_bytes() != original:
        atomic(conf, original)
    for path, prior in restore.items():
        atomic(path, prior)
    for p in paths:
        p.unlink()
    (entry / "undone").touch()
    print("Undone. Restart Pwnagotchi when ready.")


def main():
    parser = argparse.ArgumentParser(description="Crackula Community 1.1 | Offline installer")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--all", action="store_true", help="select everything present in this ZIP")
    mode.add_argument("--only", metavar="NAMES", help="comma-separated selection")
    mode.add_argument("--list", action="store_true", help="list available plugins")
    mode.add_argument("--verify", action="store_true", help="verify internal checksums")
    mode.add_argument("--undo", action="store_true", help="revert the most recent install")
    parser.add_argument("--build", type=Path, metavar="CUSTOM.zip", help="create a smaller offline package")
    parser.add_argument("--dry-run", action="store_true", help="preview installation or undo")
    args = parser.parse_args()
    if args.build and (args.undo or args.list or args.verify or args.dry_run):
        parser.error("--build accepts --only or --all, or interactive selection")
    keys, data = read_package(Path(sys.argv[0]))
    if args.verify:
        print("Verified", len(data), "members and", len(keys), "plugins.")
        return
    if args.list:
        show(keys)
        return
    if not args.undo:
        choices = choose(keys, args)
        if args.build:
            write_package(args.build, choices, data)
            return
    if not sys.platform.startswith("linux"):
        raise Stop("Install on the receiving Pi. Use --build CUSTOM.zip to select plugins on a PC.")
    if not args.dry_run and os.geteuid() != 0:
        raise Stop("Installation and undo require root on the receiving Pi.")
    if args.undo:
        undo(Path("/"), args.dry_run)
    else:
        deploy(Path("/"), choices, data, args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except (Stop, OSError, EOFError) as error:
        sys.exit("Stopped. " + str(error))
    except (ValueError, KeyError, TypeError, zipfile.BadZipFile, SyntaxError):
        sys.exit("Stopped. Check the package, Python version and installation records.")
