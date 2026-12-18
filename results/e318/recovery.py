from checkpoint_manager import Journal


def recover(folder, master, run, anchor):
    j = Journal(folder, master, run, anchor)
    return j, {x: j.status(x) for x in j.events}


class PrivateSink:
    def persist_and_verify(self, encrypted, anchor):
        raise PermissionError("External custody has not been provisioned")
