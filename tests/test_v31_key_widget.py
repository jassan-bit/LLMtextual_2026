"""La única salida del generador es una acción local de copia. Datos sintéticos."""
import shutil
import subprocess
import unittest
from unittest.mock import Mock

from colab.preparar_clave_v31 import preparar, KEY_NAME, _WIDGET


class Absent(Exception):
    pass


class Setup(unittest.TestCase):
    def setUp(self):
        self.api = Mock(SecretNotFoundError=Absent)
        self.args = dict(archivo_nuevo=True, generar=False)

    def test_no_implicit_setup(self):
        for args in ({}, {'archivo_nuevo':True}, {'generar':False}):
            with self.assertRaises(RuntimeError):
                preparar(self.api, **args)
        self.api.get.assert_not_called()

    def test_never_replace(self):
        self.api.get.return_value = 'DUMMY_PRIVATE_DATA'
        with self.assertRaisesRegex(RuntimeError, 'Ya existe') as e:
            preparar(self.api, **self.args)
        self.assertNotIn('DUMMY_PRIVATE_DATA',str(e.exception))

    def test_unavailable_blocks_setup(self):
        self.api.get.side_effect = TimeoutError('synthetic')
        with self.assertRaisesRegex(RuntimeError, 'acceso'):
            preparar(self.api, **self.args)

    def test_only_absent_offers_button(self):
        self.api.get.side_effect = Absent()
        self.assertEqual(preparar(self.api, **self.args),_WIDGET)
        self.api.get.assert_called_once_with(KEY_NAME)
        for s in ('fetch(', 'XMLHttpRequest', 'sendBeacon', 'readText(', 'console.',
                  'localStorage', 'sessionStorage', 'postMessage', 'eval(', 'innerHTML'):
            self.assertNotIn(s,_WIDGET)

    @unittest.skipUnless(shutil.which('node'), 'Node.js is optional')
    def test_synthetic_copy(self):
        script = _WIDGET.split('<script>')[1].split('</script>')[0]
        fixture = r"""
const assert = require('node:assert/strict')
const window = {isSecureContext:true}
let saved, reads=0, onCopy
const crypto={getRandomValues(b) {reads++;for(let i=0;i<b.length;i++) b[i]=i}}
const buttons={}
const root={querySelector(id){return buttons[id] ||= {addEventListener(k,cb){this.cb=cb}}}}
const document={getElementById(){return root},
 addEventListener(k,fn){onCopy=fn},removeEventListener(){onCopy=null},
 execCommand(cmd){assert.equal(cmd,'copy');onCopy({isTrusted:true,preventDefault(){},
 clipboardData:{setData(type,v){saved=v}}});return true}}
const hit=async (k,ok=true)=>buttons['#'+k].cb({isTrusted:ok})
"""
        checks = r"""
;(async()=>{
  await hit('create',false)
  await hit('probe')
  assert.equal(reads,0)
  assert.equal(saved,'E1-PRUEBA-SIN-CLAVE')
  await hit('create')
  assert.equal(reads,1)
  assert.equal(saved.length,64)
  assert.equal(saved,Buffer.from(Array.from({length:32},(_,i)=>i)).toString('hex'))
  assert(!JSON.stringify(buttons).includes(saved))
  assert.equal(onCopy,null)
  await hit('create')
  assert.equal(reads,1)
  await hit('clear')
  assert.equal(saved,'E1')
})().catch(()=>process.exitCode=1)
"""
        subprocess.run(['node','-e',fixture+script+checks],check=True,timeout=12)
