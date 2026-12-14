"""Validación del control posterior a la creación. Sin red ni secretos reales."""
import ast
import unittest
from unittest.mock import Mock, patch
import json
from pathlib import Path
from colab import verificar_indice_v31 as v
from src import v3_custody as vault
from src.v31_preflight import release, ROOT, PANEL


class Indice(unittest.TestCase):
    def setUp(self):
        self.ns = dict(GENERAR=False, PREPARAR_CUSTODIA=True, userdata=Mock(),
                       estado_v31=dict(stored=0,capacity=87,registry='demo'))
        self.ns['userdata'].get.return_value = 'dummy'

    def test_kit(self):
        r=release()
        self.assertEqual((r['kit_id'],PANEL),(v.KIT,v.PANEL))
        nb=json.loads((ROOT/'colab/E1_estructura_v3.ipynb').read_text())
        self.ns.update({n.targets[0].id:ast.literal_eval(n.value) for n in
            ast.parse(''.join(nb['cells'][1]['source'])).body
            if isinstance(n,ast.Assign) and isinstance(n.value,(ast.Constant,ast.Dict))})
        self.ns.update(ROOT_V3=ROOT,PRIV=ROOT,KIT_ID=v.KIT)
        with self.assertRaises(FileNotFoundError):
            v.comprobar_paquete(self.ns)
        self.ns['REVISION']='other'
        with self.assertRaises(ValueError):
            v.comprobar_paquete(self.ns)

    def test_tamper(self):
        for body in (b'', b'E1G1'+bytes(8220)):
            with self.assertRaises(ValueError):
                v.comprobar_cifrado(body)

    def test_guard(self):
        with patch.object(v,'comprobar_paquete'):
            for changes in [dict(GENERAR=True),dict(PREPARAR_CUSTODIA=False),
                            dict(estado_v31=dict(capacity=87,stored=1))]:
                with self.assertRaises(ValueError):
                    v.verificar_inicio({**self.ns,**changes})
        self.ns['userdata'].get.assert_not_called()

    @patch.object(v,'comprobar_paquete')
    def test_independent_reader(self, _):
        from io import StringIO
        fake = Mock(inventory={vault.INDEX:'x'},mapping={k:vault.slot_id(k) for k in vault.MEMBERS})
        def runner(code, form, offline):
            self.assertFalse(offline)
            out=StringIO()
            def init(store, *args):
                store._known={vault.INDEX:v.BLOB}
                with self.assertRaises(ValueError):
                    store._call('PUT','')
            with patch.object(vault.GitHubVault,'__init__',init), patch.object(vault,'Journal',return_value=fake), \
                    patch('sys.stdin',StringIO(json.dumps(form))),patch('sys.stdout',out):
                exec(code,{})
            return json.loads(out.getvalue())
        self.ns['aislado_v3']=runner
        self.assertEqual(v.verificar_inicio(self.ns),
                         dict(capacidad=87,indice=True,reservas=0,respuestas=0))
        fake.mapping['binding.json']='alterado'
        with self.assertRaises(ValueError):
            v.verificar_inicio(self.ns)
