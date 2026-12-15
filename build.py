"""Builds Incognito for Screen Recording with the settings of a JSONC file."""
import argparse
import ast
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
COMPILER = HERE.parents[1] / "wotmod-helper" / "wotmod.py"
sys.path.insert(0, str(COMPILER.parent))
from wotmod import (package_client_series, package_name, package_version,
                    render_banner, strip_jsonc_comments, versioned_output)

SRC = HERE / "src"
# embed() splits at "import BigWorld": config.py must come first, runtime.py second.
SOURCES = ("config", "runtime", "masks", "report", "controller", "entry")
ENTRY = Path("res/scripts/client/gui/mods/mod_incognito_for_screen_recording.py")
# Inter-OFL.txt must ship with the film: card.swf embeds the font.
RESOURCES = HERE / "resources"
ASSETS = tuple("gui/flash/incognito-for-screen-recording/" + name for name in ("card.swf", "Inter-OFL.txt"))


def read_sources():
    return b"\n\n".join((SRC / (name + ".py")).read_bytes()
                        for name in SOURCES)


def embed(source, raw):
    if len(raw) > 65536:
        raise ValueError("Die Konfigurationsdatei darf maximal 64 KiB enthalten.")
    prefix, marker, runtime = source.partition("\nimport BigWorld")
    if not marker:
        raise ValueError("Die Markierung 'import BigWorld' fehlt in der Vorlage.")
    names = {"_parse_config", "_validate_config"}
    functions = [node for node in ast.parse(prefix).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
    if len(functions) != 2 or {node.name for node in functions} != names:
        raise ValueError("Die Vorlage enthält keine eindeutige Konfigurationsprüfung.")
    validator = {"json": json, "re": re}
    exec(compile(ast.Module(body=functions, type_ignores=[]),
                 "src/config.py", "exec"), validator)
    # The mod's own parser accepts comments too; stripped, they stay out of the bytecode.
    compact = strip_jsonc_comments(raw)
    try:
        validator["_validate_config"](validator["_parse_config"](compact))
    except (KeyError, TypeError, ValueError, OverflowError, RuntimeError) as exc:
        raise ValueError(f"Ungültige Konfigurationsdatei ({exc}).") from exc
    prefix, count = re.subn(r"^DEFAULT_JSON = .*$", lambda _: "DEFAULT_JSON = " + repr(compact),
                            prefix, flags=re.MULTILINE)
    if count != 1:
        raise ValueError("Die Vorlage muss genau eine Zeile für DEFAULT_JSON enthalten.")
    return prefix + marker + runtime


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--force", action="store_true",
                        help="Vorhandenes Zielpaket nach erfolgreicher Prüfung ersetzen")
    parser.add_argument("--config", type=Path, default=HERE / "config.jsonc",
                        help="JSONC-Datei mit Build-Vorgaben (Standard: config.jsonc neben build.py)")
    parser.add_argument("--output", type=Path,
                        help="Zielpaket mit Version aus meta.xml (Standard: ../incognito-for-screen-recording.<Version>.wotmod)")
    args = parser.parse_args()
    metadata = (HERE / "meta.xml").read_bytes()
    version = package_version(metadata)
    dest = versioned_output(version, HERE.parent, "incognito-for-screen-recording", args.output)
    if dest.is_symlink() or dest.is_dir():
        raise ValueError("Das Ziel muss eine reguläre .wotmod-Datei sein.")
    if dest.exists() and not args.force:
        raise ValueError(f"Ziel existiert bereits: {dest}. Freien Pfad wählen oder --force angeben.")
    if dest.resolve().is_relative_to(RESOURCES.resolve()):
        raise ValueError("Das Ziel muss außerhalb von resources liegen.")
    source = render_banner(read_sources(), package_name(metadata), version,
                           package_client_series(metadata)).decode("utf-8-sig")
    code = embed(source, args.config.read_bytes())
    with tempfile.TemporaryDirectory(prefix="incognito-for-screen-recording-build-") as tmp:
        staged = Path(tmp)
        module = staged / ENTRY
        module.parent.mkdir(parents=True)
        module.write_bytes(code.encode("utf-8"))
        (staged / "meta.xml").write_bytes(metadata)
        for name in ASSETS:
            target = staged / "res" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(RESOURCES / name, target)
        command = [sys.executable, "-I", "-S", "-B", "-X", "utf8",
                   str(COMPILER), "compile", str(staged), str(dest)]
        if args.force:
            command.append("--force")
        subprocess.run(command, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, SyntaxError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
