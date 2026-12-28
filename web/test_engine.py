import json,tempfile,unittest
from pathlib import Path
from engine import investigate

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)
    def check_case(self,coordinates=None,raw=None,online=False,area='',deep=False):
        def run(cmd,path,timeout):
            script=Path(cmd[2]).stem
            if script=='poi':
                (path/cmd[cmd.index('--out')+1]).write_text(json.dumps({'01 Parque':[13.1,-89.2]}))
            if script=='tiles':
                (path/'sat.json').write_text('{"failed_tiles":9}')
                (path/'sat.jpg').write_bytes(b'')
            return 0 if script in ('poi','tiles') else 1
        return investigate(self.folder,raw or {},coordinates,area,online,deep,run,lambda **k:None)
    def test_gps(self):
        r=self.check_case([13.7,-89.2])
        self.assertEqual(r['lon'],-89.2)
    def test_country_not_point(self):
        r=self.check_case(raw={'ocr':[{'conf':.88,'text':'+503 2000 3000'}]})
        self.assertIn('El Salvador',r['informe'])
        self.assertIsNone(r['lat'])
    def test_hint_not_confirmation(self):
        r=self.check_case(online=True,area='Santa Ana')
        self.assertIsNone(r['lat'])
    def test_no_empty_satellite(self):
        r=self.check_case([13.7,-89.2],online=True,deep=True)
        self.assertFalse((self.folder/'sat.jpg').exists())
        self.assertIn('No se obtuvo la imagen',r['informe'])
    def test_reverse_vote(self):
        r=self.check_case(raw={'votes':{'place':{'Parque de prueba':['test']}}},online=True)
        self.assertEqual(r['confianza'],'Baja')
        self.assertEqual(r['lat'],13.1)
if __name__=='__main__':unittest.main()
