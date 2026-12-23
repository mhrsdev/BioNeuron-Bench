"""Independent arithmetic and ledger checks for archived development fixtures."""
import csv
import json
from itertools import combinations, permutations
from pathlib import Path
from statistics import fmean
import unittest

from bioneuron_bench import calibration


ROOT = Path(__file__).resolve().parents[1] / "docs"


def pairs(groups):
    return {(i,j) for i,j in combinations(range(len(groups)),2) if groups[i]==groups[j]}


class Archive(unittest.TestCase):
    def test_signed_panel(self):
        archive = json.loads((ROOT/"r2.json").read_bytes())
        data = (ROOT/"paired.csv").read_bytes()
        self.assertRaises(ValueError,calibration.replay,data+b" ")
        actual = calibration.replay(data)
        self.assertFalse(actual["official"])
        self.assertEqual(actual["original_sha256"],archive["original_sha256"])
        for name, report in actual["results"].items():
            for key in ("signed","archived_partial","balanced_percent"):
                for stat in ("mean","sd","low","high"):
                    self.assertAlmostEqual(report[key][stat],archive["results"][name][key][stat])
        rows = list(csv.DictReader(data.decode().splitlines()))
        self.assertEqual(len(rows),6370)
        self.assertEqual(len(archive["results"]),7)
        for model,summary in archive["results"].items():
            seeds = []
            for i in range(5):
                cells = {(r["axis"],r["level"]):float(r["balanced_accuracy"])
                         for r in rows if r["model"]==model and r["index"]==str(i)
                         and r["status"]=="tested" and r["axis"] not in {"efficiency","scalability"}}
                self.assertEqual(len(cells),133)
                signed = 2*fmean(cells.values())-1
                clipped = fmean(max(0,2000*v-1000) for v in cells.values())
                self.assertAlmostEqual(signed,summary["signed"]["values"][i])
                self.assertAlmostEqual(clipped,summary["archived_partial"]["values"][i])
                seeds.append(signed)
            self.assertAlmostEqual(max(0,1000*fmean(seeds)),summary["illustrative_only"])

    def test_partitions(self):
        rows = json.loads((ROOT/"m1.json").read_bytes())["runs"]
        self.assertEqual(len({r["seed"] for r in rows}),5)
        for row in rows:
            for name in ("constant","prototype"):
                trial = row[name]
                for state in ("initial","learned"):
                    observed = pairs(trial[state]["assignments"])
                    for key,metric in (("truth","ari"),("permuted","chance")):
                        expected = pairs(trial[key])
                        null = len(expected)*len(observed)/1128
                        ari = (len(observed & expected)-null)/((len(expected)+len(observed))/2-null)
                        self.assertAlmostEqual(ari,trial[state][metric])

    def test_topologies(self):
        for row in json.loads((ROOT/"m1.json").read_bytes())["runs"]:
            for arm in ("plastic","frozen"):
                graph = set()
                for phase,panel in enumerate(row[arm]):
                    goal = {edge for group in panel["groups"] for edge in permutations(group,2)}
                    self.assertEqual(len(goal),48)
                    initial = graph.copy()
                    self.assertEqual(len(panel["ledger"]),16)
                    for tick in panel["ledger"]:
                        before = graph.copy()
                        active = tick["active"]
                        if phase==0 or arm=="plastic":
                            graph = {(i,j) for i,j in graph if i not in active}
                            graph.update(permutations(active,2))
                        snapshot = {(i,j) for i,line in enumerate(tick["graph"])
                                    for j,w in enumerate(line) if w}
                        self.assertEqual(snapshot,graph)
                        self.assertEqual(tick["counts"]["births"],len(graph-before))
                        self.assertEqual(tick["counts"]["deaths"],len(before-graph))
                        events = tick["events"]
                        self.assertEqual(len(events),len(before ^ graph))
                        self.assertEqual({(e["source"],e["target"]) for e in events},before ^ graph)
                        for event in events:
                            edge = event["source"],event["target"]
                            self.assertEqual(event["previous"],int(edge in before))
                            self.assertEqual(event["current"],int(edge in graph))
                    self.assertEqual(panel["after"]["recall"],len(goal & graph)/48)
                    self.assertEqual(panel["surviving"],len(initial & graph))
