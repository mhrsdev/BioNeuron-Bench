import unittest

from bioneuron_bench import horizon_stream as hr


class Horizon(unittest.TestCase):
    def test_order_and_collision(self):
        table = hr.Store(2)
        table.write(5,0,1,2)
        self.assertEqual(table.read(5),(0,True))
        table.write(1,3,9,2)
        self.assertEqual((table.replaced,table.evicted),(1,1))
        self.assertEqual(table.read(5),(0,False))
        self.assertEqual(table.read(1),(3,True))
        self.assertTrue(hr.idle(6400))

    def test_controls_no_read_update(self):
        lag = hr.create("lag",100)
        for i in range(51):
            lag.write(i,i%4,900,1)
        self.assertEqual(lag.read(999),(0,None))
        self.assertEqual(lag.read(0),(0,None))
        lag.write(51,3,900,1)
        self.assertEqual(lag.read(0),(1,None))
        counter = hr.Counter()
        self.assertEqual([counter.read(5)[0] for _ in range(5)],[0,1,2,3,0])

    def test_paired_load(self):
        fixture = hr.cell(1,99,n=51)
        self.assertEqual(len(fixture["rows"]),20)
        self.assertEqual(len({r["inputs"] for r in fixture["rows"]}),4)
        self.assertEqual(len({r["targets"] for r in fixture["rows"]}),1)
        for row in fixture["rows"]:
            self.assertEqual(row["events"],row["h"]+102)
            if row["arm"]=="bounded":
                expected = row["regime"]=="overwrite" or row["h"]==100
                self.assertEqual(row["hits"],51 if expected else 0)
            if row["arm"]=="lag":
                self.assertEqual(row["slots"][0],row["slot_correct"][0])

    def test_idle_is_not_interference(self):
        self.assertTrue(hr.idle(400))
        for regime in hr.REGIMES:
            short = hr.trial(99,400,regime,"bounded",7)
            full = hr.trial(99,400,regime,"sized",7)
            self.assertEqual(short["hits"],0)
            self.assertEqual(full["hits"],7)
            self.assertEqual(short["inputs"],full["inputs"])
            self.assertEqual(short["targets"],full["targets"])
            self.assertEqual(short["resident"],128)

    def test_bounds(self):
        for h in (99,101,6402):
            with self.assertRaises(ValueError):
                hr.trial(733,h,"unique","bounded",3)
