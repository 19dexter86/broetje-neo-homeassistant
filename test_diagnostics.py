from unittest import TestCase
from gateway import discovery
from points import convert
class Diagnostics(TestCase):
    def test_pressures(self):
        for k,limit in [('MP20',18),('MP21',40)]:
            self.assertEqual(convert(k,'9.6',1),9.6)
            self.assertRaises(ValueError,convert,k,limit+1,1)
            self.assertEqual(discovery(k,120)[1]['unit_of_measurement'],'bar')
    def test_gas(self):
        self.assertEqual(convert('MP15',135,1),135)
        self.assertRaises(ValueError,convert,'MP15',151,1)
    def test_motors(self):
        for k in ['MP22','MP24','MP29']:
            self.assertIn('/binary_sensor/',discovery(k,120)[0])
            self.assertEqual(convert(k,0,1),'OFF')
            self.assertRaises(ValueError,convert,k,2,1)
