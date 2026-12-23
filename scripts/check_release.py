"""Audit a single wheel and sdist using the source checkout. Run on Python 3.10+."""
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
import re
import sys
import tarfile
import zipfile


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def version(path):
    match = re.search(r'^version\s*[:=]\s*"([^"]+)"', Path(path).read_text(), re.M)
    require(match, f"Missing quoted version in {path}")
    return match[1]


def check_metadata(data, release):
    info = BytesParser(policy=default).parsebytes(data)
    require(info["Name"] == "sonivestigia" and info["Version"] == release, "Wrong release")
    require(info["License-Expression"] == "MIT", "Missing MIT declaration")
    require(info["Requires-Python"] == ">=3.10", "Unexpected Python requirement")
    runtime = [req for req in info.get_all("Requires-Dist", []) if "extra ==" not in req]
    require(runtime == ["numpy>=1.23"], f"Unexpected dependencies {runtime}")


def main(folder):
    release = version("pyproject.toml")
    require(version("CITATION.cff") == release, "Citation version mismatch")
    base = f"sonivestigia-{release}"
    wheel = folder / f"{base}-py3-none-any.whl"
    source = folder / f"{base}.tar.gz"
    require(set(folder.iterdir()) == {wheel, source}, "Use a clean artifact directory")
    files = {p.relative_to("src").as_posix(): p.read_bytes()
             for p in Path("src/sonivestigia").rglob("*.py")}
    license_text = Path("LICENSE").read_bytes()
    meta = base + ".dist-info/"
    with zipfile.ZipFile(wheel) as z:
        allowed = set(files) | {meta + f for f in (
            "METADATA", "WHEEL", "RECORD", "top_level.txt", "licenses/LICENSE")}
        require(set(z.namelist()) == allowed and len(z.namelist()) == len(allowed),
                "Unexpected or missing wheel contents")
        check_metadata(z.read(meta + "METADATA"), release)
        require(z.read(meta + "licenses/LICENSE") == license_text, "Wheel license mismatch")
        for name, data in files.items():
            require(z.read(name) == data, name)

    expected = {Path(f) for f in ("LICENSE", "CITATION.cff", "pyproject.toml",
                                  "README.md", "CHANGELOG.md", "MANIFEST.in")}
    expected.update(Path("src") / name for name in files)
    for pattern in ("docs/*.md", "examples/*.py", "tests/*.py", "benchmarks/*.py",
                    "benchmarks/*.sh", "benchmarks/*.mjs", "scripts/check_release.py"):
        expected.update(Path().glob(pattern))
    generated = {"PKG-INFO", "setup.cfg"} | {
        "src/sonivestigia.egg-info/" + name for name in (
            "PKG-INFO", "SOURCES.txt", "dependency_links.txt", "requires.txt", "top_level.txt")}
    with tarfile.open(source) as tar:
        for item in tar:
            path = Path(item.name).relative_to(base)
            require(".." not in path.parts, item.name)
            if item.isdir():
                continue
            require(item.isfile(), item.name)
            data = tar.extractfile(item).read()
            if path.as_posix() in generated:
                if path.name == "PKG-INFO":
                    check_metadata(data, release)
                continue
            require(path in expected and data == path.read_bytes(), item.name)
            expected.remove(path)
    require(not expected, f"Missing from sdist {expected}")
    print(f"Verified {base} source, metadata, license and wheel")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
