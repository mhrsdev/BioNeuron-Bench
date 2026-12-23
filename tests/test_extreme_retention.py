import unittest

from bioneuron_bench.extreme_continual import Storage,measure


class Retention(unittest.TestCase):
    def test_collision(self):
        m = Storage("bounded")
        m.learn(23,0,5)
        self.assertEqual(m.predict(23,0),5)
        m.learn(151,1,7)
        self.assertEqual(m.predict(23,0),0)
        self.assertEqual(m.predict(151,0),0)
        self.assertEqual(m.predict(151,1),7)
        self.assertEqual(m.evictions,1)

    def test_script(self):
        symbols = list(range(8))
        data = ([128*i for i in range(5)],[symbols]*5,[symbols]*10,[symbols]*5,
                [4,2,3,0,1],[[True]*4+[False]*4]*5)
        r = measure(data,"bounded","immediate")
        self.assertEqual(r["lost"],28)
        self.assertEqual(r["broken_tasks"],4)
        self.assertEqual(r["immediate"],1.)
        self.assertEqual(r["first"],.125)
        r = measure(data,"associative","partial")
        self.assertEqual(r["final"],.5)
        self.assertEqual(r["updates"],20)
        self.assertIsNone(r["task_forgetting"])
        self.assertEqual(r["lost"],0)
        r = measure(data,"blind","none")
        self.assertEqual(r["final"],.125)
        self.assertEqual(r["retention"],1.)
