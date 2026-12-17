"""Rapordaki Bölüm 4 ek deneyleri. Çalıştırma: python ek_deney.py"""
import random, time
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from live import *

def vns_ops(D, start, ops, seed, iterations=100, search=two_opt):
    rng = random.Random(seed); tour = start[:]; length = tour_length(tour, D); history = [length]
    for _ in range(iterations):
        k = 0
        while k < len(ops):
            s = tour[:]
            if ops[k] == "takas": swap(s, rng)
            elif ops[k] == "ters": inversion(s, rng)
            else: s = double_bridge(s, rng)
            c = search(s, D); l = tour_length(c, D)
            if l < length: tour, length, k = c, l, 0
            else: k += 1
        history.append(length)
    return tour, history

CONFIGS = [
    ("sira", "Takas > Ters > Köprü", ["takas", "ters", "kopru"], "nn2"),
    ("sira", "Köprü > Ters > Takas", ["kopru", "ters", "takas"], "nn2"),
    ("sira", "Ters > Köprü > Takas", ["ters", "kopru", "takas"], "nn2"),
    ("tek", "Yalnız takas", ["takas"], "nn2"),
    ("tek", "Yalnız ters çevirme", ["ters"], "nn2"),
    ("tek", "Yalnız çift köprü", ["kopru"], "nn2"),
    ("baslangic", "Rastgele tur", ["takas", "ters", "kopru"], "rastgele"),
    ("baslangic", "En yakın komşu", ["takas", "ters", "kopru"], "nn"),
    ("baslangic", "NN + 2-opt", ["takas", "ters", "kopru"], "nn2"),
]

if __name__ == "__main__":
    _, D = load_instance("kroA100", 100, OPTIMUM)
    rows = []
    for group, name, ops, kind in CONFIGS:
        for seed in SEEDS:
            t = time.perf_counter()
            if kind == "rastgele": start = random_tour(100, random.Random(seed))
            else:
                start = nearest_neighbor(D, seed - 1)
                if kind == "nn2": start = two_opt(start, D)
            tour, h = vns_ops(D, start, ops, seed)
            length = verify(tour, D, h[-1])
            first = next((i for i, v in enumerate(h) if v == OPTIMUM), None)
            rows.append(dict(grup=group, ayar=name, seed=seed, start=h[0], length=length,
                             it10=h[10], first_opt=first, time=time.perf_counter() - t))
        print(name, flush=True)
    df = pd.DataFrame(rows); df.to_csv(OUT / "ek_deneyler.csv", index=False, encoding="utf-8-sig")
    for i, g in enumerate(["sira", "tek", "baslangic"], 6):
        d = df[df.grup == g]; names = list(dict.fromkeys(d.ayar))
        fig, ax = plt.subplots(figsize=(9.5, 4.6), layout="constrained")
        ax.boxplot([gap(d[d.ayar == n].length) for n in names], tick_labels=names)
        ax.set_ylabel("Optimumdan sapma (%)"); ax.grid(axis="y", alpha=.3)
        fig.savefig(OUT / f"fig{i}_{g}.png", dpi=180); plt.close(fig)
