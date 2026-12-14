"""Isolation, halt rules and release checks for the new campaign."""
import json
import unittest
from unittest.mock import Mock, patch
from src import structured_session as s
from src.colab_session import PLAN as OLD
from src.route63_colab import AUTH


class SessionTests(unittest.TestCase):
    def test_separate_budget(self):
        s.check_setup()
        self.assertNotEqual(s.PLAN,OLD)
        self.assertEqual(s.SETUP['max_requests'],87)
        self.assertFalse(s.SETUP['automatic_generation'])
        with patch.object(s,'access') as access:
            for token in (None,AUTH,'EJECUTAR'):
                with self.assertRaises(PermissionError):
                    s.launch('a','b',execute=True,permit=token,github_token='fake')
            access.assert_not_called()

    def test_frozen_compact_inputs(self):
        root=s.ROOT/'results/colab'/OLD
        if not root.is_dir():
            self.skipTest('Full checkout required for the legacy audit')
        audit=json.loads((root/'audit_a100.json').read_text())['conditions']
        for mid in s.SCOPE:
            before=s.SETUP['original_inputs'][mid]
            arm=audit[mid+'_compact']
            self.assertEqual(s.sha(''.join(arm['request_hashes'])),before['requests'])
            self.assertEqual(arm['meta']['template'],before['template'])
            rows=json.loads((root/(mid+'_compact.json')).read_text())['rows']
            self.assertEqual(before['valid'],sum(w['valid'] for w in rows))
            self.assertEqual(before['readable'],sum(w['json'] for w in rows))

    def test_llama_wall_clock_is_not_part_of_the_replay(self):
        # Same tokenizer instance, two dates. Do not override the system clock.
        tok = Mock(chat_template='synthetic', model_max_length=8192)
        def render(messages, **kwargs):
            return kwargs.get('date_string', tok.today)
        tok.apply_chat_template.side_effect = render
        def requests(renderer, mid, refs, docs, arm):
            self.assertEqual(arm,'compact')
            msg = renderer.apply_chat_template([],tokenize=False,add_generation_prompt=True)
            return [{'request_hash':s.sha(msg)} for _ in range(s.N)]
        self.assertEqual(s.SETUP['original_inputs']['B2']['date_string'],'13 Dec 2026')
        expected = s.sha(s.sha('13 Dec 2026') * s.N)
        with patch.object(s,'requests_for',side_effect=requests), patch.dict(
                s.SETUP['original_inputs']['B2'], template=s.sha('synthetic'), requests=expected):
            for today in ('14 Dec 2026','01 Jan 2027'):
                tok.today = today
                self.assertEqual(len(s.compact_inputs('B2',tok,None,None)),29)
                self.assertEqual(tok.apply_chat_template([]),today)
            tok.apply_chat_template.side_effect = lambda *a,**kw: 'different input'
            with self.assertRaisesRegex(ValueError,'B2.*huella|B2.*Huella'):
                s.compact_inputs('B2',tok,None,None)
            tok.chat_template = 'changed'
            with self.assertRaisesRegex(ValueError,'B2.*plantilla'):
                s.compact_inputs('B2',tok,None,None)

    def test_only_llama_gets_date_string(self):
        for mid in ('B1','B3'):
            tok = Mock(chat_template='synthetic')
            task = {'request_hash':s.sha('native')}
            with patch.object(s,'requests_for',return_value=[task]*s.N) as call, patch.dict(
                    s.SETUP['original_inputs'][mid], template=s.sha('synthetic'),
                    requests=s.sha(task['request_hash']*s.N)):
                s.compact_inputs(mid,tok,None,None)
                call.assert_called_once_with(tok,mid,None,None,'compact')

    def test_ledger_create_only(self):
        ledger=object.__new__(s.StructuredLedger)
        ledger.http=Mock()
        ledger.reserved=set()
        ledger.http.put.return_value.status_code=422
        with self.assertRaises(RuntimeError):
            ledger.reserve('B1')
        self.assertFalse(ledger.reserved)
        args,kw=ledger.http.put.call_args
        self.assertIn('/'+s.PLAN+'/B1_reservation.json',args[0])
        self.assertNotIn(OLD,args[0])
        self.assertNotIn('sha',kw['json'])
        with self.assertRaises(ValueError):
            ledger.publish('B1',[])
        with self.assertRaises(ValueError):
            ledger.reserve('../B1')
        ledger.http.put.assert_called_once()

    def test_aggregates_and_partial(self):
        source=json.loads((s.PRO/'demo.document.json').read_text())
        obj=json.loads((s.PRO/'demo.response.json').read_text())
        raw=json.dumps(obj,separators=(',',':'))
        mid='B1'
        rows=[dict(id=str(i),text_hash='fake'+str(i),window=j,source=source,raw=raw,
                   identity=dict(plan=s.PLAN,model=mid,request_hash='fake'),complete=True,
                   input_tokens=2,output_tokens=3,peak_bytes=1,seconds=.1,stop='EOS',
                   output_hash=s.sha(raw),changed_argmax=3)
              for i in range(17) for j in ([1,2] if i<12 else [1])]
        with self.assertRaises(ValueError):
            s.summarize(mid,rows)
        with patch.dict(s.SETUP['original_inputs'][mid],requests=s.sha('fake'*29)):
            x=s.summarize(mid,rows)
            self.assertEqual((x['valid_windows'],x['valid_documents']),(29,17))
            self.assertFalse({'rows','identity','raw','token_ids','source','grades'} & x.keys())
            self.assertNotIn('Atlas',json.dumps(x))
            self.assertIsNone(x['S'])
            self.assertIsNone(x['micro_F1'])
            rows[0].update(raw=raw[:-1],complete=False,stop='límite',output_hash=s.sha(raw[:-1]))
            x=s.summarize(mid,rows)
            self.assertEqual((x['valid_windows'],x['valid_documents'],x['truncated']),(28,16,1))
            self.assertEqual((x['NE'],x['invalid_window_dimensions']),(84,5))
            rows[0]['identity']['plan']=OLD
            with self.assertRaises(ValueError):
                s.summarize(mid,rows)
