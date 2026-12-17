from periods import Archive, ZONE, boundaries, KEYS
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
import unittest


def data(*values):
    return dict(zip(KEYS,values))


class TestArchive(unittest.TestCase):
    def setUp(self):
        self.a = Archive(':memory:')
        self.addCleanup(self.a.close)
        self.t = datetime(2026,12,14,tzinfo=ZONE)
        self.next = self.t+timedelta(minutes=2)
        self.zero = data(0,0,0,0)

    def test_partial(self):
        self.a.add(self.t,self.zero)
        self.a.add(self.next,data(4,1,3,1))
        r=self.a.report(self.next)
        self.assertEqual(r['today']['az'],3.5)
        self.assertIsNone(r['year'])
        self.assertIsNone(r['month'])
        self.assertIsNone(r['rolling365'])

    def test_reset(self):
        self.a.add(self.t,data(9,1,1,1))
        self.a.add(self.next,self.zero)
        self.a.add(self.next+timedelta(minutes=1),data(10,5,4,3))
        self.assertIsNone(self.a.report(self.next+timedelta(minutes=1))['today'])

    def test_zero(self):
        self.a.add(self.t,self.zero)
        self.a.add(self.next,self.zero)
        self.assertIsNone(self.a.report(self.next)['today']['az'])

    def test_gap(self):
        self.a.add(self.t,self.zero)
        self.a.add(self.t+timedelta(hours=1),self.zero)
        self.assertIsNone(self.a.report(self.t+timedelta(hours=1))['today'])

    def test_invalid(self):
        self.assertRaises(ValueError,self.a.add,self.t,data(-1,1,1,1))
        self.assertRaises(ValueError,self.a.add,self.t,data(float('nan'),1,1,1))
        self.assertRaises(ValueError,self.a.add,datetime(2026,1,1),self.zero)

    def test_dst(self):
        for month,day,hours in [(3,29,23),(10,25,25)]:
            start=datetime(2026,month,day,23,59,tzinfo=ZONE)
            self.assertEqual(start.timestamp()+60-boundaries(start)['today'].timestamp(),hours*3600)

    def test_persistence(self):
        with TemporaryDirectory() as d:
            t=datetime(2027,1,1,tzinfo=ZONE)
            a=Archive(d+'/test.db')
            a.add(t,self.zero)
            a.close()
            a=Archive(d+'/test.db')
            a.add(t+timedelta(minutes=2),data(5,1,3,1))
            self.assertEqual(a.report(t+timedelta(minutes=2))['year']['az'],4)
            a.close()
