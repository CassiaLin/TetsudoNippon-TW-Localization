"""開發者用：產生可攜版環境的版本與雜湊鎖定檔。

用法: python -I make_runtime_lock.py <已下載的 wheel 目錄> <輸出目錄>
wheel 目錄需先以 `pip download --no-deps --only-binary=:all: --platform win_amd64
--python-version 3.12 套件==版本` 取得清單中的套件。
"""
import hashlib
import json
import os
import sys
import urllib.request

PYTHON_URL = "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip"
PYTHON_SHA256 = "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pypi_file(name, version, suffix):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json") as response:
        files = json.load(response)["urls"]
    match = next(f for f in files if f["filename"].endswith(suffix))
    return {"url": match["url"], "sha256": match["digests"]["sha256"]}


def main():
    wheels, out = sys.argv[1:3]
    lines, pip_version = [], None
    for name in sorted(os.listdir(wheels), key=str.lower):
        project, version = name.split("-")[:2]
        if project == "pip":
            pip_version = version
            continue
        lines.append(f"{project}=={version} --hash=sha256:{sha256(os.path.join(wheels, name))}")
    with open(os.path.join(out, "requirements-lock.txt"), "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    sources = {
        "python": {"url": PYTHON_URL, "sha256": PYTHON_SHA256},
        "pip": pypi_file("pip", pip_version, "py3-none-any.whl"),
        "tpk_ar": pypi_file("tpk_ar", "0.2.4", ".tar.gz"),
    }
    with open(os.path.join(out, "runtime-sources.json"), "w", encoding="ascii", newline="\n") as f:
        json.dump(sources, f, indent=1)
    print(len(lines), "packages;", "pip", pip_version)


if __name__ == "__main__":
    main()
