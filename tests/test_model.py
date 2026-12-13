"""Автоматические тесты логики без запуска GUI."""
import tempfile
import unittest
from pathlib import Path
from model import PriceMonitor, JsonRepository, positive_number, trend, period_trend

class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)
        self.monitor=PriceMonitor(JsonRepository(self.path/'materials.json'))
    def tearDown(self): self.tmp.cleanup()
    def test_seed(self): self.assertEqual(len(self.monitor.history),3)
    def test_add_and_reload(self):
        n=self.monitor.add_material('Песок','т','1000,50');self.monitor.add_price(n,'1100')
        m=PriceMonitor(JsonRepository(self.path/'materials.json'));self.assertEqual(m.history[n][-1][1],1100);self.assertEqual(len(m.history[n]),2)
    def test_invalid(self):
        for value in ('0','-1','abc','nan','inf','0.001',''):
            with self.assertRaises(ValueError):positive_number(value)
    def test_duplicate(self):
        self.monitor.add_material('Песок','т','100')
        with self.assertRaises(ValueError):self.monitor.add_material('песок','Т','200')
    def test_threshold(self):
        n=self.monitor.add_material('Песок','т','100')
        self.assertFalse(self.monitor.set_threshold(n,'110'))
        self.assertFalse(self.monitor.add_price(n,'109'))
        self.assertTrue(self.monitor.add_price(n,'110'))
        self.assertFalse(self.monitor.set_threshold(n,''))
        self.assertFalse(self.monitor.add_price(n,'200'))
    def test_trend(self):
        self.assertIn('+10.0%',trend([['a',100],['b',110]])[0])
        self.assertIn('-10.0%',trend([['a',100],['b',90]])[0])
        self.assertIn('0%',trend([['a',100],['b',100]])[0])
        self.assertIn('+20.0%',period_trend([['a',100],['b',90],['c',120]])[0])
    def test_export(self):
        self.monitor.export(self.path/'export.csv');s=(self.path/'export.csv').read_text(encoding='utf-8-sig');self.assertIn('Материал;Дата;Цена, руб.',s);self.assertIn('Цемент',s)
if __name__=='__main__': unittest.main()
