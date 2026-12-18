"""Execute each notebook in a separate IPython CPU process with no network kernel."""

from pathlib import Path
import sys, subprocess, nbformat
from IPython.core.interactiveshell import InteractiveShell

if __name__ == "__main__":
    if len(sys.argv) == 1:
        for f in sorted(Path(__file__).parent.glob("notebooks/*.ipynb")):
            subprocess.run([sys.executable, __file__, str(f)], check=True)
    else:
        shell = InteractiveShell.instance()
        nb = nbformat.read(sys.argv[1], as_version=4)
        nbformat.validate(nb)
        n = 0
        for c in nb.cells:
            if c.cell_type == "code":
                shell.run_cell(c.source).raise_error()
                n += 1
        print("PASS", Path(sys.argv[1]).name, n)
