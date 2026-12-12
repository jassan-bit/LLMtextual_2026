"""Run every cell of the two teaching notebooks in separate IPython processes."""
from pathlib import Path
import subprocess
import sys
import nbformat
from IPython.core.interactiveshell import InteractiveShell


def run(path):
    book = nbformat.read(path, as_version=4)
    nbformat.validate(book)
    shell = InteractiveShell.instance()
    count = 0
    for cell in book.cells:
        if cell.cell_type == 'code':
            result = shell.run_cell(cell.source, store_history=False)
            result.raise_error()
            count += 1
    print(path.name, count, 'code cells passed')


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    if len(sys.argv) == 2:
        run(Path(sys.argv[1]))
    else:
        for path in sorted((root / 'notebooks').glob('*.ipynb')):
            subprocess.run([sys.executable, str(Path(__file__).resolve()), str(path)],
                           check=True, cwd=path.parent)

