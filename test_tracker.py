import unittest
import tempfile
from pathlib import Path
import main as m

class TrackerTests(unittest.TestCase):
    def test_calculation(self):
        r = m.validate_record('2026-11-30','Rice','kg',80,65)
        self.assertEqual(m.calculate_leftover(r),15)
        self.assertEqual(m.waste_percentage(80,65),18.75)
    def test_zero(self):
        self.assertIsNone(m.waste_percentage(0,0))
    def test_invalid(self):
        for p,s in [(10,12),(-1,0),('abc',0),('nan',0)]:
            with self.assertRaises(ValueError):
                m.validate_record('2026-11-30','Rice','kg',p,s)
    def test_estimate(self):
        self.assertEqual(m.demand_estimate(m.load_records(),'Sandwich','pieces'),65)
    def test_storage(self):
        old = m.FILE
        try:
            with tempfile.TemporaryDirectory() as d:
                m.FILE = Path(d)/'test.csv'
                r = m.validate_record('2026-11-30','Rice','kg',10,8)
                m.save_record(r)
                self.assertEqual(m.load_records(),[r])
                with self.assertRaises(ValueError): m.save_record(r)
        finally: m.FILE = old

if __name__ == '__main__': unittest.main()
