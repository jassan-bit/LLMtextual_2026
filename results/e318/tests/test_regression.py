from common18 import D
import importlib.util, plan, tempfile

spec = importlib.util.spec_from_file_location("legacy17", D.parent / "e317/tests.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TestLegacy(m.Checks):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, plan, "T", plan.T)
        plan.T = type(D)(tmp.name)
