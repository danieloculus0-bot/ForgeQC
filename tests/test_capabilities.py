import json
import subprocess
import sys
import unittest
from capabilities import execute, manifest


class CapabilityTests(unittest.TestCase):
    def test_manifest_and_receipt(self):
        m = manifest()
        self.assertEqual(m['contract'], 'axiom-capability/1')
        self.assertEqual([op['id'] for op in m['operations']], ['inspect_lot'])
        request = {'version':1, 'operation':'inspect_lot', 'rows':[{'serial':'A','characteristic':'hole','measured':'0.4985','lower':'0.4985','upper':'0.5015'}]}
        receipt = execute(request)
        self.assertTrue(set(m['operations'][0]['receipt']) <= receipt.keys())
        self.assertEqual(receipt['disposition'], 'ACCEPT')
        raw = subprocess.check_output([sys.executable,'-m','capabilities'], input=json.dumps(request), text=True)
        self.assertEqual(json.loads(raw), {'ok':True, **receipt})
        self.assertEqual(json.loads(subprocess.check_output([sys.executable,'-m','capabilities','--capabilities'], text=True)), m)
        for bad in ({**request,'operation':'unknown'},{**request,'version':True},{**request,'unexpected':1}):
            with self.assertRaises(ValueError):
                execute(bad)
        proc = subprocess.run([sys.executable,'-m','capabilities'],input=b'\\xff',capture_output=True)
        self.assertEqual(proc.returncode,2)
        self.assertFalse(json.loads(proc.stdout)['ok'])
