import unittest
from points import convert
from pathlib import Path
import re
class Profile(unittest.TestCase):
    def test_scale(self):
        factors=dict(re.findall(r'\[verified\.([MS]P\d+)\]\nname = "[^"]+"\nfactor = ([\d.]+)',Path(__file__).with_name('profile.example.toml').read_text()))
        self.assertEqual(len(factors),33)
        self.assertEqual(convert('MP89',3.2,float(factors['MP89'])),3200)
        self.assertEqual(convert('MP83',850,float(factors['MP83'])),850)
