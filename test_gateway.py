"""SIMULATION ONLY. No broker, no serial hardware."""
import unittest
from probe import command, parse, read
from points import convert, period_ratio, POINTS
from gateway import discovery


class Tests(unittest.TestCase):
    def test_commands(self):
        for k in POINTS:
            self.assertRegex(command(k), r"^(SP|MP),NR=[0-9]+$")
        for k in ["MP0,VAL=1", "SP13,ORF=0", "MP999", "LIN"]:
            self.assertRaises(ValueError, command, k)

    def test_response(self):
        for r in ["MP,NR=50,NAME=X,VAL=1", "ERR", "MP,NR=5,NAME=X,VAL=nan",
                  "MP,NR=5,NAME=X,VAL=2,VAL=1"]:
            self.assertRaises(ValueError, parse, "MP5", r)

    def test_counter(self):
        self.assertRaises(ValueError, convert, "MP52", 10, 1, 11)
        self.assertRaises(ValueError, convert, "MP52", "inf", 1)
        self.assertEqual(convert("MP89", 30, 100), 3000)

    def test_ha(self):
        for k in POINTS:
            topic, data = discovery(k, 90)
            self.assertNotIn("command_topic", data)
            self.assertEqual(data["expire_after"], 270)
        self.assertEqual(discovery("MP53", 60)[1]["state_class"], "total_increasing")
        self.assertIn("binary_sensor", discovery("MP31", 60)[0])

    def test_ratio(self):
        end = dict(MP52=450, MP53=100, MP54=150, MP55=50)
        zero = dict.fromkeys(end, 0)
        self.assertEqual(round(period_ratio(zero, end), 2), 4.0)
        self.assertIsNone(period_ratio(end, zero))
        self.assertIsNone(period_ratio(end, end))

    def test_guard(self):
        class Fake:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def login(self, **kw):
                self.send_request("MP,NR=0,VAL=3")

            def send_request(self, cmd):
                raise AssertionError(cmd)
        self.assertRaises(PermissionError, read, Fake(), ["MP0"])

    def test_serial(self):
        from unittest.mock import patch
        try:
            from htheatpump.htheatpump import HtHeatpump
            from htheatpump.protocol import add_checksum, verify_checksum
        except ModuleNotFoundError as e:
            self.skipTest(str(e))

        sent = []

        class Wire:
            is_open = True

            def close(self):
                self.is_open = False

            def write(self, data):
                if not verify_checksum(data):
                    raise AssertionError("checksum")
                cmd = data[7:-1].decode()
                sent.append(cmd)
                answer = {"~LIN;": "OK", "~LOUT;": "OK",
                          "~SP,NR=9;": "SP,NR=9,ID=9,NAME=3.0.38K,VAL=8744,MAX=0",
                          "~MP,NR=52;": "MP,NR=52,ID=52,NAME=SIM,VAL=123,MAX=999"}[cmd]
                payload = ("~" + answer + ";\r\n").encode()
                self.buf = add_checksum(bytes.fromhex("02 fd e0 d0 00 00") +
                                        bytes([len(payload)]) + payload)
                return len(data)

            def read(self, n):
                data, self.buf = self.buf[:n], self.buf[n:]
                return data

        with patch("serial.Serial", return_value=Wire(), create=True):
            version, data = read(HtHeatpump(device="SIM", baudrate=19200, exclusive=True),
                                 ["MP52"])
        self.assertEqual(version, ("3.0.38K", 8744))
        self.assertEqual(data["MP52"]["VAL"], "123")
        self.assertEqual(sent, ["~LIN;", "~SP,NR=9;", "~MP,NR=52;", "~LOUT;"])
