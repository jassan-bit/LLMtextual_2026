from secure_storage import *
import jsonschema

STATES = ["pending", "started", "completed", "encrypted", "persisted", "authenticated"]


class Journal:
    def __init__(self, folder, master, run, anchor=None):
        self.root = Path(folder)
        self.root.mkdir(mode=0o700, exist_ok=True)
        require(
            not self.root.is_symlink() and not (self.root.stat().st_mode & 0o077),
            "private folder",
        )
        self.master = master
        self.run = run
        self.seq = 0
        self.prev = "0" * 64
        self.events = {}
        self.salts = set()
        for file in sorted(self.root.glob("*.box")):
            require(file == self.path() and not file.is_symlink(), "sequence")
            self.accept(file.read_bytes())
        if anchor is not None:
            require(self.anchor() == anchor, "rollback")
        self.interrupted = any(self.root.glob(".partial-*"))

    def anchor(self):
        return dict(version=1, count=self.seq, head=self.prev)

    def path(self):
        return self.root / ("%08d.box" % self.seq)

    def validate(self, e):
        require(e["run"] == self.run and e["id"] and e["state"] in STATES)
        old = self.events.get(e["id"], [])
        require(
            len(old) < len(STATES) and STATES[len(old)] == e["state"],
            "duplicate or illegal transition",
        )
        if e["state"] == "completed":
            jsonschema.validate(e["data"], read("config/record_schema.json"))
        else:
            require(e["data"] is None)

    def accept(self, b):
        require(b[44:76] not in self.salts, "reused salt")
        ev = unseal(self.master, self.seq, self.prev, b)
        self.validate(ev)
        self.events.setdefault(ev["id"], []).append(ev)
        self.salts.add(b[44:76])
        self.prev = sha(b)
        self.seq += 1

    def append(self, i, state, data=None):
        require(not self.interrupted)
        e = dict(run=self.run, id=i, state=state, data=data)
        self.validate(e)
        b = seal(self.master, self.seq, self.prev, e)
        require(b[44:76] not in self.salts)
        path = self.path()
        commit(path, b)
        self.accept(path.read_bytes())

    def status(self, i):
        s = self.events[i][-1]["state"]
        return "unknown" if s == "started" else s

    def finalize(self, i):
        s = self.status(i)
        require(s in STATES[2:])
        for t in STATES[STATES.index(s) + 1 :]:
            self.append(i, t)
        return self.events[i][2]["data"]
