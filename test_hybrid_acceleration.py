import unittest
from hybrid_acceleration import Detection, HybridTracker

class TrackerTests(unittest.TestCase):
    def test_stable_id_and_motion(self):
        t = HybridTracker(max_distance_px=50)
        first = t.update([Detection(0, 0, 10, 10)], 1.0)
        second = t.update([Detection(10, 0, 20, 10)], 1.1)
        self.assertEqual(first[0].id, second[0].id)
        self.assertGreater(second[0].predicted_center[0], first[0].predicted_center[0])

    def test_empty_and_expiry(self):
        t = HybridTracker(max_missed_frames=1)
        t.update([Detection(0, 0, 10, 10)], 1.0)
        self.assertEqual(t.update([], 1.1), [])
        t.update([], 1.2)
        self.assertEqual(t.update([Detection(0, 0, 10, 10)], 1.3)[0].id, 2)

    def test_class_isolation(self):
        t = HybridTracker()
        a = t.update([Detection(0, 0, 10, 10, label=0)], 1.0)[0]
        b = t.update([Detection(0, 0, 10, 10, label=1)], 1.1)[0]
        self.assertNotEqual(a.id, b.id)

    def test_reject_bad_time(self):
        t = HybridTracker()
        t.update([], 1.0)
        with self.assertRaises(ValueError):
            t.update([], 1.0)

if __name__ == '__main__':
    unittest.main()
