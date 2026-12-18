"""Hazır dosyaları ve algoritma kurallarını denetle. Çıktıların üzerine yazmaz."""
import random
import unittest
import pandas as pd

import live as m


class ProjectTests(unittest.TestCase):
    def test_reference(self):
        coords, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        self.assertEqual(len(coords), 100)
        for i in range(100):
            self.assertEqual(matrix[i][i], 0)
            for j in range(100):
                self.assertEqual(matrix[i][j], matrix[j][i])

    def test_small_tour(self):
        matrix = m.build_distance_matrix([(0, 0), (6, 4), (0, 4), (6, 0)])
        crossing = [0, 1, 2, 3]
        self.assertEqual(m.tour_length(crossing, matrix), 26)
        self.assertEqual(m.tour_length(m.two_opt(crossing, matrix), matrix), 20)
        self.assertEqual(crossing, [0, 1, 2, 3])
        with self.assertRaises(ValueError):
            m.verify([0, 1, 2, 2], matrix)

    def test_neighborhoods_and_crossover(self):
        original = list(range(100))
        for seed in range(1, 101):
            rng = random.Random(seed)
            tour = original[:]
            m.swap(tour, rng)
            self.assertEqual(sorted(tour), original)
            m.inversion(tour, rng)
            self.assertEqual(sorted(tour), original)
            child = m.double_bridge(tour, rng)
            self.assertEqual(sorted(child), original)
            self.assertEqual(sorted(m.order_crossover(child, tour, rng)), original)

    def test_replay(self):
        _, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        initial = m.two_opt(m.nearest_neighbor(matrix, 0), matrix)
        a = m.vns(matrix, initial, 3, 1, iterations=3)
        b = m.vns(matrix, initial, 3, 1, iterations=3)
        self.assertEqual(a, b)
        self.assertEqual(len(a[1]), 4)
        self.assertEqual(m.verify(a[0], matrix), a[1][-1])

    def test_ga_stopping_rule(self):
        _, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        h = []
        initial, n0 = m.ga(matrix, 0, 1)
        tour, count = m.ga(matrix, None, 1, generations=3, history=h)
        self.assertEqual((n0, count, len(h)), (0, 3, 4))
        self.assertEqual(m.verify(initial, matrix), h[0])
        self.assertEqual(m.verify(tour, matrix), h[-1])

    def test_ga_1000_outputs(self):
        _, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        fixed = pd.read_csv(m.OUT / "ga_1000_sonuclari.csv").set_index("seed")
        timed = pd.read_csv(m.OUT / "ga_sonuclari.csv").set_index("seed")
        tours = pd.read_csv(m.OUT / "ga_1000_turlari.csv").set_index("seed")
        traces = pd.read_csv(m.OUT / "ga_1000_yakinsama.csv").set_index("generation")
        for frame in [timed, fixed, tours]:
            self.assertEqual(frame.index.tolist(), list(m.SEEDS))
        self.assertEqual(traces.index.tolist(), list(range(1001)))
        for seed in m.SEEDS:
            curve = traces[f"seed_{seed}"]
            self.assertTrue(curve.is_monotonic_decreasing)
            self.assertEqual(fixed.at[seed, "generations"], 1000)
            self.assertEqual(curve.at[1000], fixed.at[seed, "length"])
            self.assertAlmostEqual(m.gap(curve.at[1000]), fixed.at[seed, "gap"])
            tour = [city - 1 for city in tours.loc[seed]]
            self.assertEqual(m.verify(tour, matrix), curve.at[1000])
            # Süre sınırlı deney farklı bir bilgisayarda 1.000 nesli aşabilir.
            checkpoint = timed.at[seed, "generations"]
            if checkpoint <= 1000:
                self.assertEqual(curve.at[checkpoint], timed.at[seed, "length"])

    def test_extra_experiments(self):
        import ek_deney as ek

        _, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        extra = pd.read_csv(m.OUT / "ek_deneyler.csv")
        start = pd.read_csv(m.OUT / "baslangic_sonuclari.csv").set_index("seed")
        self.assertEqual(len(extra), 90)
        for name, rows in extra.groupby("ayar", sort=False):
            self.assertEqual(sorted(rows.seed), list(m.SEEDS), name)
        self.assertGreaterEqual(extra.length.min(), 21282)
        self.assertTrue((extra.it10 >= extra.length).all())
        nn2 = extra[extra.ayar == "NN + 2-opt"].set_index("seed")
        nn = extra[extra.ayar == "En yakın komşu"].set_index("seed")
        for seed in m.SEEDS:
            self.assertEqual(nn2.at[seed, "start"], start.at[seed, "nn2_length"])
            self.assertEqual(nn.at[seed, "start"], start.at[seed, "nn_length"])
        # Ek deneydeki "Takas > Ters > Köprü" sırası ana VNS (k = 3) ile aynı çalışmalı.
        initial = m.two_opt(m.nearest_neighbor(matrix, 0), matrix)
        a = m.vns(matrix, initial, 3, 1, iterations=5)[1]
        b = ek.vns_ops(matrix, initial, ["takas", "ters", "kopru"], 1, iterations=5)[1]
        self.assertEqual(a, b)

    def test_saved_outputs(self):
        def read(name):
            return pd.read_csv(m.OUT / (name + ".csv"))

        _, matrix = m.load_instance("kroA100", 100, 21282, quiet=True)
        main = read("vns_sonuclari")
        history = read("yakinsama")
        start = read("baslangic_sonuclari")
        self.assertEqual(history.iteration.tolist(), list(range(101)))
        self.assertEqual(read("ga_sonuclari").seed.tolist(), list(m.SEEDS))
        for name in ["esit_sure", "parametre_sonuclari"]:
            frame = read(name)
            self.assertEqual(len(frame), 30)
            for k in (1, 2, 3):
                self.assertEqual(sorted(frame[frame.k == k].seed), list(m.SEEDS))
            self.assertLess(abs(frame.gap-m.gap(frame.length)).max(), 1e-8)
        self.assertEqual(len(main), 10)
        for row in read("vns_turlari").itertuples(index=False):
            i = row.seed - 1
            tour = [v-1 for v in row[:-1]]
            series = history[f"seed_{row.seed}"]
            self.assertTrue(series.is_monotonic_decreasing)
            self.assertEqual(series.iloc[0], start.nn2_length.iloc[i])
            self.assertEqual(series.iloc[-1], main.length.iloc[i])
            self.assertEqual(m.verify(tour, matrix), series.iloc[-1])
        self.assertEqual(m.verify(m.read_tour(m.OUT / "en_iyi.tour"), matrix), main.length.min())


if __name__ == "__main__":
    unittest.main(verbosity=2)
