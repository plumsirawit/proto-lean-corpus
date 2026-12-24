"""Invented offline controls. No Lean, corpus, or inherited runtime needed."""
import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from batch_v1 import SCHEMA, batch, check, compact, programs, seal, sha


class Controls(unittest.TestCase):
    def setUp(self):
        self.frame = compact(['by skip',['Test.lean',['review',[0,7]]]]) + b'\n'
        self.graph = [0,[['const',[[],'proof'],[]]]]
        self.steps = dict(span=[3,7],address=[0],kind='skip',ids_before=['a'],ids_after=[],
                          before=['a'],after=[],pair_id=sha(compact([['a'],'skip'])))
        self.b = dict(source_frame_sha256=sha(b'by skip'),module_path='Test.lean',parent=[0,7,0,7],
                      by_span=[0,7],steps=[self.steps],original_graph=sha(compact(self.graph)),
                      replay_graph=sha(compact(self.graph)),target={},lean_binary='control',checker=programs())
        self.rows = [['inventory',[[0,7],[[0,7],1]]],['span',[3,[7,['skip',[[0]]]]]],
                     ['states',[['a'],[[],[['a'],[]]]]],['fresh',[['a'],[]]],
                     ['graphs',self.graph,self.graph],['proof',[0,[True,[True,['1','1']]]]]]

    def test_mutations(self):
        self.assertTrue(check(self.b,self.frame,compact(['compare_receipt',self.rows])))
        for i in range(6):
            rows = self.rows.copy()
            rows[i] = rows[(i+1)%6]
            with self.assertRaises((ValueError,TypeError,IndexError)):
                check(self.b,self.frame,compact(['compare_receipt',rows]))

    def test_resume(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            binding = compact(self.b)
            key = sha(binding)
            dest = root/key
            dest.mkdir()
            (dest/'binding.json').write_bytes(binding)
            (dest/'frame.jsonl').write_bytes(self.frame)
            plan = root/'plan'
            seal(plan,dict(schema=SCHEMA,invented=True,items=[dict(key=key,frame=sha(self.frame))],
                           programs=programs(),target={},lean_binary='control',environment='invented'))
            pin = sha(plan.read_bytes())
            results = root/'results'
            item = results/key
            item.mkdir(parents=True)
            stop = root/'STOP'
            def decision():
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    batch(plan,pin,results,[stop])
                return __import__('json').loads(out.getvalue())['decision']
            self.assertEqual(decision(),'pending')
            data=compact(['compare_receipt',self.rows])
            (item/'stdout').write_bytes(data)
            (item/'stderr').write_bytes(b'')
            seal(item/'receipt.json',dict(schema=SCHEMA,key=key,snapshot=pin,environment='invented',
                 frame=sha(self.frame),exit=0,stdout=sha(data),stderr=sha(b''),seconds=1))
            self.assertEqual(decision(),'native_match')
            (item/'stdout').write_bytes(data+b' ')
            self.assertEqual(decision(),'process')
            stop.touch()
            with self.assertRaisesRegex(ValueError,'STOP'):
                decision()


if __name__ == '__main__':
    unittest.main()
