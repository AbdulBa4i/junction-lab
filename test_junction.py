import unittest
from importlib.util import find_spec

from junction import SCENARIOS, arrivals, green_time, simulate, summarize


class SimulationTests(unittest.TestCase):
    def test_green_limits(self):
        self.assertEqual([green_time(n) for n in (0, 20, 200)], [8, 35, 35])

    def test_mid_phase_surge_does_not_extend_adaptive_green(self):
        # North starts empty, then gets a surge after its duration is set.
        empty = (0, 0, 0, 0)
        rows = simulate([empty, (20, 1, 0, 0)] + [empty] * 10)
        self.assertEqual([r["phase"] for r in rows[:11]], ["green"] * 8 + ["yellow"] * 3)
        self.assertEqual(rows[10]["North"], 13)
        self.assertEqual(rows[11]["lane"], "East")
        self.assertEqual(rows[11]["wait_served"], 10)

    def test_phase_and_wait(self):
        rows = simulate([(1, 1, 0, 0)] + [(0, 0, 0, 0)] * 5, 2)
        self.assertEqual([row["phase"] for row in rows], ["green"]*2 + ["yellow"]*3 + ["green"])
        self.assertEqual(rows[-1]["lane"], "East")
        self.assertEqual(rows[-1]["wait_served"], 5)
        self.assertEqual(summarize(rows)["vehicle_seconds"], 5)

    def test_reproducible_and_conserved(self):
        for scenario in SCENARIOS:
            trace = arrivals(scenario, 900, 42)
            self.assertEqual(trace, arrivals(scenario, 900, 42))
            for fixed in (20, None):
                result = summarize(simulate(trace, fixed))
                self.assertEqual(sum(map(sum, trace)), result["served"] + result["remaining"])

    def test_empty(self):
        self.assertIsNone(summarize(simulate([(0, 0, 0, 0)]))["p95_wait"])

    def test_queued_vehicles_contribute_to_delay(self):
        rows = simulate([(3, 0, 0, 0), (0, 0, 0, 0)])
        self.assertEqual(summarize(rows)["vehicle_seconds"], 3)

    def test_bad_arrivals(self):
        for invalid in [[(1, 1)], [(0, 0, 0, -1)]]:
            with self.assertRaises(ValueError):
                simulate(invalid)

    @unittest.skipUnless(find_spec("cv2"), "Optional OpenCV dependency")
    def test_motion_regions(self):
        import numpy as np
        from motion import count_regions
        mask = np.zeros((100, 100), dtype=np.uint8)
        mask[10:40, 10:40] = mask[60:90, 60:90] = mask[1, 1] = 255
        self.assertEqual(count_regions(mask, 500), 2)
        self.assertEqual(count_regions(mask, 1000), 0)
