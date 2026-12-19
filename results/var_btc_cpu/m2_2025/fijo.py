from pathlib import Path
import hashlib,json
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    assert __debug__
    for name,h in [('privado.json','f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db'),
        ('base_pca.csv','e2ce523b8fa66ba7c128841a654400e44c5cacb01888348f937083810475b331'),
        ('factor_diario.csv','3ee4429bb2b1c0b162b66b4bca95dcf6f4db94eb4861af81559391ca162c29e2'),
        ('pca.json','f9ef416171a6cbe89d720602cf61f10a5359b795613c95c94668558ac264f511')]:
        assert digest(name)==h
