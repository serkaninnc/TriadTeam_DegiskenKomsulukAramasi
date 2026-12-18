import math
import random
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OPTIMUM = 21282
SEEDS = range(1, 11)
MAX_ITER = 100
BASE = Path(__file__).resolve().parent
OUT = BASE / "graphs"


def gap(length, optimum=OPTIMUM):
    return 100 * (length - optimum) / optimum


def read_tsp(path):
    file_path = Path(path)
    text = file_path.read_text()
    lines = text.splitlines()

    coords = []
    in_coords = False
    for line in lines:
        line = line.strip()
        if line == "NODE_COORD_SECTION":
            in_coords = True
        elif line == "EOF":
            break
        elif in_coords:
            parts = line.split()
            x = float(parts[1])
            y = float(parts[2])
            coords.append((x, y))
    return coords


def distance(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    exact = math.sqrt(dx ** 2 + dy ** 2)
    return int(exact + 0.5)


def build_distance_matrix(cities):
    n = len(cities)
    D = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(distance(cities[i], cities[j]))
        D.append(row)
    return D


def tour_length(tour, D):
    total = 0
    for i in range(len(tour) - 1):
        total = total + D[tour[i]][tour[i + 1]]
    total = total + D[tour[-1]][tour[0]]
    return total


def read_tour(path):
    file_path = Path(path)
    text = file_path.read_text()
    lines = text.splitlines()

    tour = []
    in_tour = False
    for line in lines:
        line = line.strip()
        if line == "TOUR_SECTION":
            in_tour = True
        elif in_tour:
            if line == "-1":
                break
            city_number = int(line)
            tour.append(city_number - 1)
    return tour


def nearest_neighbor(D, start=0):
    n = len(D)
    tour = [start]
    unvisited = []
    for city in range(n):
        if city != start:
            unvisited.append(city)

    while len(unvisited) > 0:
        last = tour[-1]
        nearest = unvisited[0]
        for city in unvisited:
            if D[last][city] < D[last][nearest]:
                nearest = city
        tour.append(nearest)
        unvisited.remove(nearest)
    return tour


def two_opt(tour, D):
    # İki ayrık kenarı değiştir. Tam taramada kazanç kalmayınca dur.
    tour = tour[:]
    n = len(tour)
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            if i == 0:
                last_j = n - 2
            else:
                last_j = n - 1
            for j in range(i + 2, last_j + 1):
                a = tour[i]
                b = tour[i + 1]
                c = tour[j]
                if j + 1 == n:
                    d = tour[0]
                else:
                    d = tour[j + 1]
                old_edges = D[a][b] + D[c][d]
                new_edges = D[a][c] + D[b][d]
                if new_edges < old_edges:
                    segment = tour[i + 1:j + 1]
                    segment.reverse()
                    tour[i + 1:j + 1] = segment
                    improved = True
    return tour


def swap(tour, rng):
    positions = rng.sample(range(len(tour)), 2)
    i = positions[0]
    j = positions[1]
    temp = tour[i]
    tour[i] = tour[j]
    tour[j] = temp


def inversion(tour, rng):
    positions = rng.sample(range(len(tour)), 2)
    i = min(positions)
    j = max(positions)
    segment = tour[i:j + 1]
    segment.reverse()
    tour[i:j + 1] = segment


def double_bridge(tour, rng):
    # Dört parçayı yönlerini koruyarak A, D, C, B sırasıyla birleştir.
    cuts = rng.sample(range(1, len(tour)), 3)
    cuts.sort()
    a = cuts[0]
    b = cuts[1]
    c = cuts[2]
    part_a = tour[:a]
    part_b = tour[a:b]
    part_c = tour[b:c]
    part_d = tour[c:]
    return part_a + part_d + part_c + part_b


def vns(D, start_tour, k_max, seed, iterations=MAX_ITER, time_limit=None):
    """Ana deneyde dış iterasyonu, ek kontrolde süreyi sabit tutar."""
    start = time.perf_counter()
    rng = random.Random(seed)
    tour = start_tour[:]
    length = tour_length(tour, D)
    history = [length]

    trials = 0
    accepted = [0, 0, 0]
    while True:
        # Her dış iterasyon, art arda k_max başarısız denemeyle tamamlanır.
        if time_limit is None:
            if len(history) - 1 >= iterations:
                break
        elif time.perf_counter() - start >= time_limit:
            break
        k = 0
        while k < k_max:
            shaken = tour[:]
            if k == 0:
                swap(shaken, rng)
            elif k == 1:
                inversion(shaken, rng)
            else:
                shaken = double_bridge(shaken, rng)

            # Sarsılmış adayın yerel optimumunu bul.
            trials += 1
            candidate = two_opt(shaken, D)
            candidate_length = tour_length(candidate, D)
            if candidate_length < length:
                # Sadece sıkı iyileşmeyi kabul et ve takasa dön.
                accepted[k] += 1
                tour = candidate
                length = candidate_length
                k = 0
            else:
                k = k + 1
        history.append(length)
    return tour, history, trials, accepted


def random_tour(n, rng):
    tour = list(range(n))
    rng.shuffle(tour)
    return tour


def tournament(population, lengths, k, rng):
    candidates = rng.sample(range(len(population)), k)
    winner = candidates[0]
    for i in candidates:
        if lengths[i] < lengths[winner]:
            winner = i
    return population[winner]


def order_crossover(p1, p2, rng):
    n = len(p1)
    positions = rng.sample(range(n), 2)
    a = min(positions)
    b = max(positions)

    child = [None] * n
    for i in range(a, b + 1):
        child[i] = p1[i]

    reading_order = []
    for i in range(b + 1, n):
        reading_order.append(i)
    for i in range(0, b + 1):
        reading_order.append(i)

    remaining = []
    for i in reading_order:
        city = p2[i]
        if city not in child:
            remaining.append(city)

    k = 0
    for i in reading_order:
        if child[i] is None:
            child[i] = remaining[k]
            k = k + 1
    return child


def ga(D, time_limit, seed, pop_size=100, pc=0.9, pm=0.5, k=5, elite=2, *, generations=None, history=None):
    start = time.perf_counter()
    generation = 0
    rng = random.Random(seed)
    n = len(D)

    population = []
    for _ in range(pop_size):
        population.append(random_tour(n, rng))

    # Dersin GA döngüsü. Süreye ilk popülasyon da dahil.
    while True:
        lengths = []
        for tour in population:
            lengths.append(tour_length(tour, D))

        pairs = []
        for i in range(pop_size):
            pairs.append((lengths[i], i))
        pairs.sort()

        if history is not None:
            history.append(pairs[0][0])
        if generations is None:
            done = time.perf_counter() - start >= time_limit
        else:
            done = generation >= generations
        if done:
            return population[pairs[0][1]], generation

        new_population = []
        for e in range(elite):
            new_population.append(population[pairs[e][1]][:])

        while len(new_population) < pop_size:
            p1 = tournament(population, lengths, k, rng)
            p2 = tournament(population, lengths, k, rng)
            if rng.random() < pc:
                child = order_crossover(p1, p2, rng)
            else:
                child = p1[:]
            if rng.random() < pm:
                inversion(child, rng)
            new_population.append(child)

        population = new_population
        generation += 1


def summary_row(name, lengths, times):
    lengths = pd.Series(lengths)
    return {
        "Yöntem": name,
        "En iyi": lengths.min(),
        "Ortalama": round(lengths.mean(), 1),
        "Standart sapma": round(lengths.std(), 1),
        "Optimumdan sapma % (ort.)": round(gap(lengths.mean()), 2),
        "Optimumdan sapma % (en iyi)": round(gap(lengths.min()), 2),
        "Süre (s)": round(float(np.mean(times)), 6),
    }


def verify(tour, D, expected=None):
    if sorted(tour) != list(range(len(D))):
        raise ValueError("Tur bütün şehirleri birer kez içermiyor.")
    value = tour_length(tour, D)
    if expected is not None and value != expected:
        raise ValueError(f"Beklenen tur uzunluğu {expected}, ölçülen {value}.")
    return value


def load_instance(name, size, optimum, quiet=False):
    cities = read_tsp(BASE / "data" / (name + ".tsp"))
    if len(cities) != size:
        raise ValueError("Veri kümesinin boyutu hatalı.")
    D = build_distance_matrix(cities)
    # Referans tur sadece ölçümü denetler. Aramaya girdi olarak verilmez.
    reference = read_tour(BASE / "data" / (name + ".opt.tour"))
    value = verify(reference, D, optimum)
    if not quiet:
        print(len(cities), "şehir | optimal tur uzunluğu:", value)
    return cities, D


def save(rows, name):
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / (name + ".csv"), index=False, encoding="utf-8-sig")
    return frame


def run_ga_1000():
    """Aynı GA için sabit nesil deneyi. Ana deneyin dosyalarını değiştirmez."""
    OUT.mkdir(exist_ok=True)
    _, D = load_instance("kroA100", 100, OPTIMUM)
    rows, histories, tours = [], [], []
    for seed in SEEDS:
        history = []
        t0 = time.perf_counter()
        tour, count = ga(D, None, seed, generations=1000, history=history)
        elapsed = time.perf_counter() - t0
        length = verify(tour, D, history[-1])
        if count != 1000 or len(history) != 1001 or any(a < b for a, b in zip(history, history[1:])):
            raise ValueError("GA nesil geçmişi geçersiz.")
        rows.append(dict(seed=seed, length=length, time=elapsed, gap=gap(length), generations=count))
        histories.append(history)
        tours.append([seed] + [city + 1 for city in tour])
        print("GA", seed, "tohumunda", count, "nesil,", length, "birim,", round(elapsed, 3), "s")
    save(rows, "ga_1000_sonuclari")
    df = pd.DataFrame(dict(enumerate(histories, 1)))
    df.columns = ["seed_" + str(s) for s in SEEDS]
    df.index.name = "generation"
    df.to_csv(OUT / "ga_1000_yakinsama.csv", encoding="utf-8-sig")
    pd.DataFrame(tours, columns=["seed"] + [f"city_{i+1}" for i in range(len(D))]).to_csv(
        OUT / "ga_1000_turlari.csv", index=False, encoding="utf-8-sig")


def run():
    OUT.mkdir(exist_ok=True)
    cities, D = load_instance("kroA100", 100, OPTIMUM)
    baseline = []
    starts = {}
    for seed in SEEDS:
        t0 = time.perf_counter()
        first = nearest_neighbor(D, seed - 1)
        t1 = time.perf_counter()
        initial = two_opt(first, D)
        t2 = time.perf_counter()
        starts[seed] = initial
        # Dosyadaki şehir numarası 1'den, Python indisi 0'dan başlar.
        baseline.append(dict(seed=seed, start_city=seed, nn_length=verify(first, D),
                             nn_time=t1-t0, nn2_length=verify(initial, D), nn2_time=t2-t0))
    base = save(baseline, "baslangic_sonuclari")
    params, histories, routes = [], [], []
    for k in (1, 2, 3):
        for seed in SEEDS:
            t0 = time.perf_counter()
            tour, history, count, accepted = vns(D, starts[seed], k, seed)
            elapsed = time.perf_counter() - t0 + baseline[seed-1]["nn2_time"]
            length = verify(tour, D, history[-1])
            if length < OPTIMUM or any(a < b for a, b in zip(history, history[1:])):
                raise ValueError("VNS geçmişi geçersiz.")
            params.append(dict(k=k, seed=seed, length=length, time=elapsed, gap=gap(length),
                               trials=count, swap_ok=accepted[0], inversion_ok=accepted[1],
                               bridge_ok=accepted[2]))
            if k == 3:
                histories.append(history)
                routes.append([city+1 for city in tour])
        group = [row for row in params if row["k"] == k]
        label = ["takas", "takas+ters çevirme", "takas+ters çevirme+çift köprü"][k - 1]
        print(f"k={k} ({label}) | ortalama:", round(float(np.mean([r["length"] for r in group])), 1),
              "| en iyi:", min(r["length"] for r in group),
              "| süre:", round(float(np.mean([r["time"] for r in group])), 2))
    frame = save(params, "parametre_sonuclari")
    main = save(frame[frame.k == 3], "vns_sonuclari")
    save(pd.DataFrame(np.array(histories).T, columns=[f"seed_{i}" for i in SEEDS])
         .rename_axis("iteration").reset_index(), "yakinsama")
    save(pd.DataFrame(routes, columns=[f"city_{i}" for i in range(1, 101)])
         .assign(seed=list(SEEDS)), "vns_turlari")
    best = routes[int(np.argmin(main.length.to_numpy()))]
    (OUT / "en_iyi.tour").write_text(
        "NAME : TriadTeam-kroA100\nTYPE : TOUR\nDIMENSION : 100\nTOUR_SECTION\n"
        + "\n".join(map(str, best)) + "\n-1\nEOF\n", encoding="ascii")
    verify(read_tour(OUT / "en_iyi.tour"), D, main.length.min())

    # GA'ya ve ek kontrole ana VNS'nin ortalama toplam süresini ayır.
    budget = main.time.mean()
    genetic, equal = [], []
    for seed in SEEDS:
        t0 = time.perf_counter()
        tour, generation = ga(D, budget, seed)
        elapsed = time.perf_counter() - t0
        length = verify(tour, D)
        genetic.append(dict(seed=seed, length=length, time=elapsed, gap=gap(length),
                            generations=generation, budget=budget))
    ga_frame = save(genetic, "ga_sonuclari")
    methods = {
        "En yakın komşu": (base.nn_length, base.nn_time),
        "En yakın komşu + 2-opt": (base.nn2_length, base.nn2_time),
        "Genetik algoritma": (ga_frame.length, ga_frame.time),
        "VNS": (main.length, main.time),
    }
    table = save([summary_row(name, *values) for name, values in methods.items()],
                 "karsilastirma_tablosu")
    print()
    print(table.round({"Süre (s)": 3}).to_string(index=False))

    for seed in SEEDS:
        setup = baseline[seed-1]["nn2_time"]
        # Başlangıç sırasını döndürerek aynı ayarın daima önce koşmasını önle.
        for shift in range(3):
            k = 1 + (seed - 1 + shift) % 3
            t0 = time.perf_counter()
            tour, history, count, _ = vns(D, starts[seed], k, seed,
                                          time_limit=max(0, budget-setup))
            elapsed = time.perf_counter() - t0 + setup
            length = verify(tour, D, history[-1])
            equal.append(dict(k=k, seed=seed, length=length, gap=gap(length),
                              time=elapsed, iterations=len(history)-1, trials=count, budget=budget))
    save(equal, "esit_sure")



def plots():
    # Kayıtlı tabloları kullandığı için çizim aşamasında deney tekrarı gerekmez.
    from matplotlib.ticker import FuncFormatter
    teal = "#087971"
    navy = "#173653"
    red = "#b94b2b"
    plt.rcParams.update({"font.size": 11, "axes.spines.right": False,
                         "axes.spines.top": False, "axes.edgecolor": "#94a9b6",
                         "axes.titleweight": "bold", "axes.titlepad": 14,
                         "axes.titlecolor": navy, "axes.labelcolor": navy,
                         "axes.labelpad": 8, "text.color": navy,
                         "xtick.color": navy, "ytick.color": navy})
    def load(name):
        return pd.read_csv(OUT / (name + ".csv"))

    def tr(value, digits=2):
        return f"{value:.{digits}f}".replace(".", ",")

    def canvas():
        fig, ax = plt.subplots(figsize=(9.5, 5.15), layout="constrained")
        ax.grid(axis="y", color="#d9e4eb", linewidth=0.7)
        ax.set_axisbelow(True)
        return fig, ax

    def finish(fig, name):
        fig.savefig(OUT / (name + ".png"), dpi=220)
        plt.close(fig)

    coords = read_tsp(BASE / "data" / "kroA100.tsp")
    best = read_tour(OUT / "en_iyi.tour")
    length = verify(best, build_distance_matrix(coords))
    xs, ys = zip(*(coords[i] for i in best + [best[0]]))
    fig, ax = canvas()
    ax.plot(xs, ys, "-o", color=teal, lw=1.7, ms=5, mfc=navy, mec="white", mew=0.55)
    ax.set_aspect("equal", adjustable="box")
    ax.set(xlabel="X koordinatı", ylabel="Y koordinatı",
           title=f"kroA100    En iyi VNS turu {length} birim, sapma %{tr(gap(length))}")
    finish(fig, "fig1_en_iyi_tur")

    history = load("yakinsama").set_index("iteration")
    fig, ax = canvas()
    ax.fill_between(history.index, history.min(axis=1), history.max(axis=1),
                    color="#acd8d2", alpha=0.85, label="En iyi ve en kötü arasındaki aralık")
    ax.plot(history.index, history.mean(axis=1), color=navy, lw=2.3, label="10 koşunun ortalaması")
    ax.axhline(OPTIMUM, linestyle="--", color=red, lw=1.5, label="Optimum (21 282)")
    ax.set(xlabel="Dış iterasyon", ylabel="Tur uzunluğu", xlim=(0, 100),
           title="kroA100    Üç komşuluklu VNS’nin yakınsaması")
    ax.legend(frameon=False, loc="upper right")
    finish(fig, "fig2_yakinsama")

    def boxes(values, labels):
        fig, ax = canvas()
        colors = ["#52749a", "#a06838", "#875d89", teal]
        if len(values) == 3:
            colors.pop(2)
        box = ax.boxplot(values, tick_labels=labels, patch_artist=True, widths=0.46,
                         showfliers=False, medianprops=dict(color=navy, linewidth=2.1),
                         whiskerprops=dict(color=navy), capprops=dict(color=navy))
        for i, group in enumerate(values):
            box["boxes"][i].set(facecolor=colors[i]+"35", edgecolor=colors[i])
            # Çakışan sonuçları ayırmak için noktaları yalnız yatay yönde kaydır.
            ax.scatter(i+1+np.linspace(-0.16, 0.16, len(group)), group, s=32,
                       color=colors[i], edgecolors="white", linewidths=0.6, zorder=4)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
        ax.set_ylabel("Optimumdan sapma (%)")
        return fig, ax

    params = load("parametre_sonuclari")
    fig, ax = boxes([params[params.k == k].gap for k in (1, 2, 3)],
                    ["k = 1\nTakas", "k = 2\n+ Ters çevirme", "k = 3\n+ Çift köprü"])
    ax.set(xlabel="Kullanılan komşuluklar (her ayarda 10 koşu)",
           title="kroA100    100 dış iterasyonda komşuluk sayısının etkisi")
    finish(fig, "fig3_parametre")

    base = load("baslangic_sonuclari")
    values = [gap(base.nn_length), gap(base.nn2_length),
              load("ga_sonuclari").gap, load("vns_sonuclari").gap]
    labels = ["En yakın komşu", "Komşu + 2-opt", "Genetik algoritma", "VNS"]
    fig, ax = boxes(values, [f"{s}\nOrt. %{tr(v.mean())}" for s, v in zip(labels, values)])
    ax.set_yscale("symlog", linthresh=1)
    ax.set_yticks([0, 0.25, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 300])
    ax.set_ylim(-0.07, max(300, max(v.max() for v in values)*1.2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    ax.set(title="kroA100    Dört yöntemde sapma dağılımı",
           xlabel="Yöntem (dikey eksen %1’e kadar doğrusal, sonrasında logaritmik)")
    finish(fig, "fig4_karsilastirma")


    control = load("esit_sure")
    fig, ax = plt.subplots(figsize=(9.5, 4.1), layout="constrained")
    ax.grid(axis="y", color="#d9e4eb")
    ax.set_axisbelow(True)
    # İki durdurma kuralında ortalamalar doğrudan karşılaştırılır.
    for df, offset, color, name in [(params, -0.18, navy, "100 dış iterasyon"),
                                     (control, 0.18, teal, "Yaklaşık eşit süre")]:
        values = df.groupby("k").gap.mean()
        bars = ax.bar(values.index + offset, values, 0.34, color=color, label=name)
        ax.bar_label(bars, labels=[tr(v, 4) for v in values], padding=3, fontsize=10)
    ax.set_xticks([1, 2, 3], ["k = 1", "k = 2", "k = 3"])
    ax.set(ylim=(0, max(params.gap.mean(), params.groupby("k").gap.mean().max(),
                        control.groupby("k").gap.mean().max()) * 1.2),
           ylabel="Ortalama sapma (%)", xlabel="Komşuluk sayısı",
           title="kroA100    Durdurma kuralına göre ortalama sapma")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    ax.legend(frameon=False)
    finish(fig, "fig5_esit_sure")



if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Triad Team VNS deneyleri")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--ga-1000", action="store_true", help="Yalnızca 1.000 nesillik ek GA deneyini çalıştır.")
    options.add_argument("--plots-only", action="store_true", help="Kayıtlı sonuçlardan grafikleri çiz.")
    # VS Code etkileşimli penceresinin eklediği argümanlar yok sayılır.
    args, _ = parser.parse_known_args()
    if args.ga_1000:
        run_ga_1000()
    else:
        if not args.plots_only:
            run()
        plots()
    print("\nTamamlandı. Çıktılar:", OUT.name)
