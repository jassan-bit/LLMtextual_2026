"""Rebuild a small, deterministic Colab archive without private files or test rows."""
import sys,io,csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from src.colab_validation import pack

NAMES=('src/__init__.py src/common.py src/route63.py src/pilot_metrics.py src/evaluation.py '
       'src/route63_colab.py src/colab_session.py src/colab_ledger.py replication/extraction.py replication/verifier.py '
       'protocol/splits/validation.csv protocol/tokenizers.csv protocol/preregistration.json '
       'protocol/input_hashes.sha256 protocol/prompt_v2.txt protocol/extraction.schema.json '
       'protocol/route63/plan.json protocol/route63/format_en.txt').split()

def build(target):
    items={name:(root/name).read_bytes() for name in NAMES}
    spans='results/tables/segments.csv'
    with (root/spans).open() as source:
        rd=csv.DictReader(source)
        buf=io.StringIO()
        writer=csv.DictWriter(buf,fieldnames=rd.fieldnames,lineterminator='\n')
        writer.writeheader()
        writer.writerows(r for r in rd if r['particion']=='validation')
        items[spans]=buf.getvalue()
    return pack(target,items)
if __name__=='__main__':
    print(build(Path(sys.argv[1])))

