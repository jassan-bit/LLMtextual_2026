"""The only permitted remote target is the authenticated private repository."""

from panel19 import require, sha, p
from secure_storage import seal, unseal
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.hashes import SHA256
import requests, base64, re


class PrivateStore:
    def __init__(self, token, repo_id, run, master):
        require(
            re.fullmatch("[a-f0-9]{32}", run)
            and len(master) == 32
            and token
            and repo_id
        )
        self.run = run
        self.repo_id = str(repo_id)
        self.key = HKDF(
            algorithm=SHA256(), length=32, salt=bytes.fromhex(run), info=b"E319/private"
        ).derive(master)
        self.http = requests.Session()
        self.http.trust_env = False
        self.http.headers["Authorization"] = "Bearer " + token
        self.root = "https://api.github.com/repos/jassan-bit/LLMtextual_2026_private"
        self.verify()

    def request(self, verb, suffix, code, **kwargs):
        r = self.http.request(
            verb, self.root + suffix, timeout=15, allow_redirects=False, **kwargs
        )
        require(r.status_code == code, "remote custody")
        return r.json()

    def verify(self):
        d = self.request("GET", "", 200)
        require(
            str(d["id"]) == self.repo_id
            and d["full_name"] == "jassan-bit/LLMtextual_2026_private"
            and d["visibility"] == "private"
            and d["private"] is True
            and not d["archived"]
            and d["permissions"]["push"] is True,
            "visibility",
        )

    def path(self, i):
        require(type(i) == int and i >= 0)
        return "/contents/e319/" + self.run + "/%05d.box" % i

    def read(self, i, previous, anchor):
        self.verify()
        d = self.request("GET", self.path(i), 200, params={"ref": anchor["commit"]})
        b = base64.b64decode(d["content"])
        require(sha(b) == anchor["head"] and anchor["count"] == i + 1)
        return unseal(self.key, i, previous, b)

    def put(self, i, previous, event):
        self.verify()
        blob = seal(self.key, i, previous, event)
        result = self.request(
            "PUT",
            self.path(i),
            201,
            json={
                "message": "Authenticated checkpoint",
                "content": base64.b64encode(blob).decode(),
            },
        )
        anchor = dict(count=i + 1, head=sha(blob), commit=result["commit"]["sha"])
        require(self.read(i, previous, anchor) == event)
        return anchor
