"""Single writer POSIX journal, one fresh HKDF subkey per transition."""

from common18 import *
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.exceptions import InvalidTag
import tempfile


def key(master, salt, seq):
    require(len(master) == 32 and len(salt) == 32)
    return HKDF(
        algorithm=SHA256(),
        length=32,
        salt=salt,
        info=b"E318/journal/" + seq.to_bytes(8, "big"),
    ).derive(master)


def seal(master, seq, prev, data):
    salt = os.urandom(32)
    head = b"E318" + seq.to_bytes(8, "big") + bytes.fromhex(prev) + salt
    nonce = os.urandom(12)
    return (
        head
        + nonce
        + AESGCM(key(master, salt, seq)).encrypt(nonce, p.encode(data).encode(), head)
    )


def unseal(master, seq, prev, blob):
    require(
        len(blob) >= 104
        and blob[:44] == b"E318" + seq.to_bytes(8, "big") + bytes.fromhex(prev),
        "header",
    )
    return p.strict(
        AESGCM(key(master, blob[44:76], seq))
        .decrypt(blob[76:88], blob[88:], blob[:76])
        .decode()
    )


def commit(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".partial-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(name, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        require(path.read_bytes() == data)
    finally:
        os.unlink(name)
