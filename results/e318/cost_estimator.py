from common18 import *
import pandas as pd


def estimate():
    rows = []
    # Alpha, generated tokens per document, added tokens per question, load, overhead, safety
    for name, (a, y, extra, load, over, safety) in dict(
        low=(0.05, 256, 64, 3, 1, 0.15),
        central=(0.10, 512, 160, 5, 1.5, 0.25),
        conservative=(0.17, 1024, 320, 7, 2, 0.35),
        stress=(0.25, 1536, 768, 8, 3, 0.5),
        caps=(0.25, 1536, None, 8, 3, 0.5),
    ).items():
        f = pd.read_csv(D / "tables/lengths.csv")
        for n in [1, 5, 10, 20]:
            x = f[f.n == max(n, 5)].iloc[0]
            total = (
                (x.extract + x.P3) / x.n * n + 5 * n * extra if extra else 6 * n * 6144
            )
            pre = total * 3621.28 * a / 114846 / 60
            dec = n * y * 3621.28 * (1 - a) / 111375 / 60
            minutes = (pre + dec + load + over) * (1 + safety)
            rows.append(
                dict(
                    scenario=name,
                    n=n,
                    requests=6 * n,
                    forward=n * (y + 5),
                    input=round(total, 2),
                    output=n * y,
                    prefill_min=round(pre, 3),
                    decode_min=round(dec, 3),
                    setup=load,
                    other=over,
                    safety=safety,
                    minutes=round(minutes, 3),
                    units=round(minutes * 9.59 / 60, 4),
                    per_dimension=round(minutes * 9.59 / 300, 4),
                    per_decision=round(minutes * 9.59 / (300 * n), 4),
                    authorized=0,
                )
            )
    return rows


if __name__ == "__main__":
    table("gpu_budget_scenarios", estimate())
