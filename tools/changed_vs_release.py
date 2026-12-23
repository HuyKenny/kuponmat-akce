"""Changed /akce/ pages against the last published release (replaces the FTP manifest diff since kuponmat.cz is on Pages).

    python -m tools.changed_vs_release dist        # -> dist/changed-urls.txt
Downloads the current release asset site/akce.tar.gz (public URL), compares index.html hashes with dist/akce.
"""
import hashlib
import io
import sys
import tarfile
from pathlib import Path

import requests

SITE = "https://kuponmat.cz"
URL = "https://github.com/HuyKenny/kuponmat-akce/releases/download/site/akce.tar.gz"


def main():
    dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    old = {}
    try:
        r = requests.get(URL, timeout=120)
        r.raise_for_status()
        with tarfile.open(fileobj=io.BytesIO(r.content), mode="r:gz") as t:
            for m in t.getmembers():
                if m.isfile() and m.name.endswith("index.html"):
                    old[m.name[len("akce/"):]] = hashlib.sha1(t.extractfile(m).read()).hexdigest()
    except Exception as e:   # first run / no release: announce nothing rather than everything
        print("no previous release:", e, file=sys.stderr)
        (dist / "changed-urls.txt").write_text("")
        return
    root = dist / "akce"
    new = {str(p.relative_to(root)): hashlib.sha1(p.read_bytes()).hexdigest() for p in root.rglob("index.html")}
    changed = [k for k, h in new.items() if old.get(k) != h] + [k for k in old if k not in new]
    urls = sorted({SITE + "/akce/" + (str(Path(k).parent) + "/" if str(Path(k).parent) != "." else "") for k in changed})
    (dist / "changed-urls.txt").write_text("\n".join(urls))
    print(f"changed pages {len(urls)} (of {len(new)})", file=sys.stderr)


if __name__ == "__main__":
    main()
