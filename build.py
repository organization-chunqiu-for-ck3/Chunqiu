"""Build or verify 东周列国-春秋（BC636） against local game and parent files."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
from tempfile import TemporaryDirectory


ROOT = Path(__file__).absolute().parent
PARENT = Path("workshop/content/1158310/3828404105")
GAME = Path("common/Crusader Kings III/game")
MOD = "cq_zhouxia"
GIT_DIR = ROOT / "git-parent"


def checked(path):
    """Never follow symlinks or Windows junctions, including parent directories."""
    path = Path(os.path.abspath(path.expanduser()))
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            break
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f"Refusing redirected path: {part}")
    return path


def relative(key):
    for part in key.split("/"):
        if (part in ("", ".", "..") or part.endswith((" ", ".")) or
                re.search(r'[<>:"\\|?*\x00-\x1f]', part) or PureWindowsPath(part).is_reserved()):
            raise ValueError(f"Unsafe module path: {key!r}")
    return Path(key)


def raw(path):
    if not checked(path).is_file():
        raise ValueError(f"Missing regular file: {path}")
    return path.read_bytes()


def upstream(args):
    roots = {}
    libraries = []
    for kind, suffix, explicit in (("parent", PARENT, args.parent), ("game", GAME, args.game)):
        if explicit:
            roots[kind] = checked(explicit)
            if not roots[kind].is_dir():
                raise ValueError(f"Invalid --{kind} directory: {roots[kind]}")
            libraries.append(roots[kind].parents[len(suffix.parts)-1]
                             if len(roots[kind].parents) >= len(suffix.parts) else roots[kind].anchor)
    if os.name == "nt":
        libraries.append(Path(os.getenv("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Steam/steamapps")
        libraries.extend(Path(f"{drive}:/SteamLibrary/steamapps") for drive in "CDEFG")
    else:
        libraries.extend([Path.home()/".local/share/Steam/steamapps",
                          Path.home()/"Library/Application Support/Steam/steamapps"])
    for kind, suffix in (("parent", PARENT), ("game", GAME)):
        if kind not in roots:
            for library in libraries:
                path = Path(library)/suffix
                if path.is_dir():
                    roots[kind] = checked(path)
                    break
        if kind not in roots:
            raise ValueError(f"Specify --{kind} pointing to your local {suffix.as_posix()}")
    if args.git_parent:
        roots["workshop"] = roots["parent"]
        roots["parent"] = checked(args.git_parent)
        if not roots["parent"].is_dir() or roots["parent"] == roots["workshop"]:
            raise ValueError("Supply a separate dmcq checkout for --git-parent")
    return roots


def manifest_for(use_git):
    manifest = json.loads(raw(ROOT/"module.json").decode("utf-8"))
    overrides = set()
    if use_git:
        changes = json.loads(raw(GIT_DIR/"overrides.json").decode("utf-8"))
        manifest["outputs"].update(changes["outputs"])
        manifest["patches"].update(changes["patches"])
        for key in changes["workshop_inputs"]:
            manifest["patches"][key]["from"] = "workshop"
        overrides = changes["outputs"].keys() - manifest["patches"].keys()
        print(f"Git parent: dmcq {changes['revision']}")
    else:
        print("Workshop parent: 大梦春秋III 1.21.2.1")
    return manifest, overrides


def restore(path, patch):
    # Offsets refer to decoded text. A CRLF checkout and a LF checkout
    # of the same upstream revision should produce identical output.
    source = raw(path).decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    if sha256(source.encode("utf-8")).hexdigest() != patch["source_sha256"]:
        raise ValueError(f"Upstream version mismatch: {path}")
    pieces = []
    for op in patch["ops"]:
        if isinstance(op, str):
            pieces.append(op)
        elif (isinstance(op, list) and len(op) == 2 and all(type(i) is int for i in op)
              and 0 <= op[0] <= op[1] <= len(source)):
            pieces.append(source[op[0]:op[1]])
        else:
            raise ValueError(f"Invalid slice for {path}")
    text = "".join(pieces)
    if patch["crlf"]:
        text = text.replace("\n", "\r\n")
    return text.encode("utf-8-sig" if patch["bom"] else "utf-8")


def build(manifest, roots, overrides, dev):
    outputs, patches = manifest["outputs"], manifest["patches"]
    if (manifest["id"] != MOD or "descriptor.mod" not in outputs
            or "descriptor.mod" in patches or not patches.keys() <= outputs.keys()
            or len({key.casefold() for key in outputs}) != len(outputs)):
        raise ValueError("Invalid module manifest")
    files = {}
    for key, expected in outputs.items():
        rel = relative(key)
        if key in patches:
            patch = patches[key]
            data = restore(roots[patch["from"]]/rel, patch)
        else:
            base = GIT_DIR if key in overrides else ROOT
            data = raw(base/"src"/rel)
        if (not dev or key in patches) and sha256(data).hexdigest() != expected:
            raise ValueError(f"Output hash mismatch: {key}")
        files[key] = data
    return files


def verify_tree(folder, files):
    if not checked(folder).is_dir():
        raise ValueError(f"Expected output folder: {folder}")
    seen = set()
    for entry in folder.rglob("*"):
        if checked(entry).is_dir():
            continue
        key = entry.relative_to(folder).as_posix()
        if key not in files or raw(entry) != files[key]:
            raise ValueError(f"Different or extra output: {entry}. Choose another --out directory.")
        seen.add(key)
    if seen != files.keys():
        raise ValueError(f"Incomplete output in {folder}. Choose another --out directory.")


def publish(out, mod, files, descriptor, roots):
    out = checked(out)
    folder, outer = checked(out/mod), checked(out/(mod+".mod"))
    for source in (ROOT/"src", GIT_DIR, ROOT/"reference", *roots.values()):
        if out.is_relative_to(source) or source.is_relative_to(folder):
            raise ValueError(f"Output overlaps input: {source}")
    if outer.exists() and raw(outer) != descriptor:
        raise ValueError(f"Refusing to overwrite {outer}. Choose another --out directory.")
    if folder.exists():
        verify_tree(folder, files)
    else:
        out.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=f".{mod}-", dir=out) as tmp:
            stage = Path(tmp)/mod
            for key, data in files.items():
                path = stage/key
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(data)
            verify_tree(stage, files)
            stage.rename(folder)
    if not outer.exists():
        with outer.open("xb") as stream:
            stream.write(descriptor)
    if raw(outer) != descriptor:
        raise ValueError(f"Descriptor verification failed: {outer}")
    print(f"Verified {folder} and {outer}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, default=os.getenv("CK3_PARENT_DIR"),
                        help="Workshop directory 3828404105")
    parser.add_argument("--git-parent", type=Path,
                        help="also use dmcq checkout 3572173 for the Git adaptation")
    parser.add_argument("--game", type=Path, default=os.getenv("CK3_GAME_DIR"),
                        help="Crusader Kings III/game directory")
    parser.add_argument("--out", type=Path, default=ROOT/"dist/mod", help="output mod directory")
    parser.add_argument("--check", action="store_true", help="verify in memory without writing files")
    parser.add_argument("--dev", action="store_true", help="allow local edits to files in src/")
    args = parser.parse_args()
    roots = upstream(args)
    manifest, overrides = manifest_for(args.git_parent is not None)
    files = build(manifest, roots, overrides, args.dev)
    mod = manifest["id"]
    text = files["descriptor.mod"].decode("utf-8-sig").rstrip()
    if re.search(r"(?im)^\s*path\s*=", text):
        raise ValueError("The inner descriptor must not set a path")
    descriptor = (text + f'\npath="mod/{mod}"\n').encode("utf-8")
    print(f"{mod}: {len(files)} outputs, {len(manifest['patches'])} verified patches"
          + (" (development mode)" if args.dev else ""))
    if not args.check:
        publish(args.out, mod, files, descriptor, roots)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SystemExit(f"Build failed: {error}") from error
