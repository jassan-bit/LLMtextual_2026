"""Relectura autenticada en CPU del índice inicial de E1, sin función de escritura."""
from hashlib import sha256
from pathlib import Path
import json

KIT = 'cf12e47cc5fb38f5c55441237de1a022dfc788c33cfe7326275b882d24f942b0'
PANEL = '2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6'
COMMIT = '82b4194e6fd20ce5d125fa967241bd2719052ce9'
BLOB = 'db33e7ca96c6c85e02e6b9dadb4b2bb6bc25d389'
ENVELOPE = '716e85cdf31ac9cac90ebd4eef7484e14ac6028f9c5eed4312b2396dfc118968'


def comprobar_paquete(ns):
    """Verifica los componentes cargados por el cuaderno, antes de pedir secretos."""
    tag = ns['DIGEST'] + ns['REVISION'] + json.dumps(ns['HUELLAS'], sort_keys=True)
    if ns['KIT_ID'] != KIT or sha256(tag.encode()).hexdigest() != KIT:
        raise ValueError('Identidad de paquete incorrecta')
    if len(ns['HUELLAS']) != 6 or any(
        sha256((Path(ns['ROOT_V3']) / p).read_bytes()).hexdigest() != h
        for p, h in ns['HUELLAS'].items()
    ):
        raise ValueError('Los componentes de la revisión no coinciden')
    if sha256((Path(ns['PRIV']) / 'validation_17.json').read_bytes()).hexdigest() != PANEL:
        raise ValueError('Panel incorrecto')


def comprobar_cifrado(body):
    """Permite cotejar la copia pública cifrada sin conocer la clave."""
    if (len(body) != 8224 or not body.startswith(b'E1G1')
            or sha256(body).hexdigest() != ENVELOPE):
        raise ValueError('La copia no coincide con la revisión inicial')
    return True


def verificar_inicio(ns):
    """Ejecutar en el espacio del cuaderno después de su control de custodia.

    Solo es válido mientras aún no haya vinculación ni reservas. No inicializa,
    actualiza o repara el índice. Los datos privados se pasan por entrada estándar.
    """
    if ns['PREPARAR_CUSTODIA'] is not True or ns['GENERAR'] is not False:
        raise ValueError('Se requiere el modo de comprobación sin inferencia')
    comprobar_paquete(ns)
    estado = ns['estado_v31']
    if estado['capacity'] != 87 or estado['stored'] != 0:
        raise ValueError('No corresponde al estado inicial. Auditar sin reiniciar.')
    lectura = """
import json, sys
from src.v3_custody import GitHubVault, Journal, INDEX, SLOTS, MEMBERS, slot_id
class SoloLectura(GitHubVault):
    def _call(self, method, *args, **kwargs):
        if method != 'GET':
            raise ValueError('Solo se admite consulta')
        return super()._call(method, *args, **kwargs)
a = json.load(sys.stdin)
s = SoloLectura(a['token'], a['key'])
j = Journal(s, a['pinned'])
if set(j.inventory) != {INDEX} or s._known[INDEX] != a['blob']:
    raise ValueError('El archivo ya no está en su estado inicial')
if (SLOTS != 87 or j.mapping != {k: slot_id(k) for k in MEMBERS}
        or len(set(j.mapping.values())) != 2*SLOTS + 2):
    raise ValueError('Identificadores inesperados')
print(json.dumps(dict(capacidad=SLOTS, indice=True, reservas=0, respuestas=0)))
"""
    return ns['aislado_v3'](lectura, dict(
        token=ns['userdata'].get('GITHUB_TOKEN').strip(),
        key=ns['userdata'].get('E1_ARCHIVE_KEY').strip(),
        pinned=estado['registry'], blob=BLOB), offline=False)
