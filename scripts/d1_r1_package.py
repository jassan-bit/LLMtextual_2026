"""Build the offline R1 verification package from frozen ciphertext only."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/d1-r1"
PIN = "005ca155bb7a76c0ac798cad79900948ad7c5c03c66998c2209700e4721a27c9"

def build():
    manifest = (SOURCE / "SHA256SUMS").read_bytes()
    if sha256(manifest).hexdigest() != PIN:
        raise ValueError("Unexpected manifest")
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        def add(name, data):
            info = ZipInfo(name)
            info.create_system = 3
            archive.writestr(info, data)
        add("SHA256SUMS", manifest)
        for line in manifest.decode().splitlines():
            digest, name = line.split()
            data = (SOURCE / name).read_bytes()
            if sha256(data).hexdigest() != digest:
                raise ValueError("Invalid ciphertext package")
            add(name, data)
    return buffer.getvalue()

if __name__ == "__main__":
    content = build()
    if sha256(content).hexdigest() not in (ROOT / "protocol/d1-r1/Verificar_D1.html").read_text():
        raise ValueError("Package does not match the pinned digest")
    with Path(sys.argv[1]).open("xb") as out:
        out.write(content)
