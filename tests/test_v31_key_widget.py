"""La única salida del generador es una transferencia local. Datos sintéticos."""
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
        for s in ('fetch(', 'XMLHttpRequest', 'sendBeacon', 'clipboard', 'execCommand', 'console.',
                  'localStorage', 'sessionStorage', 'postMessage', 'eval(', 'innerHTML'):
            self.assertNotIn(s,_WIDGET)

    @unittest.skipUnless(shutil.which('node'), 'Node.js is optional')
    def test_synthetic_drag(self):
        script = _WIDGET.split('<script>')[1].split('</script>')[0]
        fixture = r"""
const assert = require('node:assert/strict')
const window = {isSecureContext:true}
let saved, reads=0, buffer
const crypto={getRandomValues(b) {reads++;buffer=b;for(let i=0;i<b.length;i++) b[i]=i}}
const buttons={}
const root={querySelector(id){return buttons[id] ||= {addEventListener(k,cb){this[k]=cb}}}}
const document={getElementById(){return root}}
const hit=(ok=true)=>{
  let cancelled=false
  buttons['#create'].dragstart({isTrusted:ok,preventDefault(){cancelled=true},
    dataTransfer:{setData(k,x){assert.equal(k,'text/plain');saved=x}}})
  return cancelled
}
"""
        checks = r"""
assert(hit(false))
window.isSecureContext=false
assert(hit())
assert.equal(reads,0)
window.isSecureContext=true
assert(!hit())
assert.equal(reads,1)
assert.equal(saved.length,64)
assert.equal(saved,Buffer.from(Array.from({length:32},(_,i)=>i)).toString('hex'))
assert(!JSON.stringify(buttons).includes(saved))
assert(buffer.every(x=>x===0))
buttons['#create'].dragend()
assert(buttons['#create'].disabled)
assert(hit())
assert.equal(reads,1)
"""
        subprocess.run(['node','-e',fixture+script+checks],check=True,timeout=12)
