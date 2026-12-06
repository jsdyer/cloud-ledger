import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from refresh import rules,select_row,verify,fiscal_bounds,ROOT
class Selection(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((ROOT/'config.json').read_text())
        self.config['suppliers']['Another']=['Société Exemple']
        self.matchers=rules(self.config)
        self.row=dict(reporting_period='2023-2024-Q4',vendor_name='Other',owner_org='abc',instrument_type='A',original_value='2',amendment_value='-1.55',contract_value='0.45',reference_number='r',procurement_id='p',description_en='',comments_en='',additional_comments_en='',description_fr='',comments_fr='',additional_comments_fr='',contract_date='',number_of_bids='',solicitation_procedure='')
    def pick(self,**changes):
        return select_row(dict(self.row,**changes),self.config['start'],self.matchers)
    def test_alias_and_wording(self):
        self.assertIsNone(self.pick(comments_en='cloudy'))
        self.assertIsNone(self.pick(vendor_name='Société Exemple Consulting'))
        self.assertEqual(self.pick(vendor_name='SOCIETE-EXEMPLE')[1],'Another')
        r=self.pick(additional_comments_fr='Infonuagique et Azure')
        self.assertEqual(r[12],['Cloud wording','Azure'])
        self.assertFalse(r[18])
        self.assertEqual(r[5],-155)
        self.assertEqual(self.pick(vendor_name='Think On, Inc.',comments_en='Google-Cloud')[12],['Cloud wording','Google Cloud'])
    def test_invalid_periods(self):
        self.assertIsNone(self.pick(reporting_period='2016-2017-Q4',comments_en='Azure'))
        self.assertIsNone(self.pick(reporting_period='2026-2029-Q2',comments_en='Azure'))
        self.assertEqual(fiscal_bounds('2023-2024-Q4'),('2024-01-01','2024-03-31'))
    def test_checksum(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'file';p.write_bytes(b'abc')
            expected=dict(size=3,hash='900150983cd24fb0d6963f7d28e17f72')
            verify(p,expected)
            p.write_bytes(b'abd')
            with self.assertRaises(ValueError):verify(p,expected)
