from common18 import *

os.environ["SOURCE_DATE_EPOCH"] = "1797552000"
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd, numpy as np
from matplotlib.patches import FancyBboxPatch

blue = "#18354B"
teal = "#12776B"
amber = "#AC561B"
grey = "#577287"
pale = "#E7F1F1"
mpl.rcParams.update(
    {
        "svg.hashsalt": "E318",
        "pdf.fonttype": 42,
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "text.color": blue,
        "xtick.color": blue,
        "ytick.color": blue,
        "axes.labelcolor": blue,
    }
)


def panel(i, title, note):
    global fig, ax, num
    num = i
    fig = plt.figure(figsize=(8, 3.4))
    fig.text(0.045, 0.9, "E3.18    /    %02d" % i, color=teal, weight="bold")
    fig.text(0.24, 0.89, title, weight="bold", size=14)
    fig.text(0.045, 0.045, note, color=grey, size=9)
    ax = fig.add_axes([0.1, 0.235, 0.85, 0.56])
    ax.tick_params(length=0)


def finish():
    for ext in ["svg", "pdf"]:
        fig.savefig(D / "figures" / ("f%02d." % num + ext))
    atlas.savefig(fig)
    plt.close(fig)


def flow(i, title, steps, note):
    panel(i, title, note)
    ax.set_position([0.03, 0.19, 0.94, 0.57])
    ax.axis("off")
    for j, (a, b) in enumerate(steps):
        x = 0.01 + j * 0.25
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.2),
                0.21,
                0.6,
                boxstyle="round,pad=0.007,rounding_size=.02",
                facecolor=pale if j < 3 else blue,
                edgecolor="none",
            )
        )
        c = blue if j < 3 else "white"
        ax.text(x + 0.105, 0.625, a, weight="bold", ha="center", color=c)
        ax.text(x + 0.105, 0.41, b, ha="center", va="center", color=c, fontsize=9)
        if j < 3:
            ax.annotate(
                "",
                xy=(x + 0.245, 0.5),
                xytext=(x + 0.22, 0.5),
                arrowprops=dict(arrowstyle="->", color=teal),
            )
    finish()


def bar(i, title, note, names, vals, colors):
    panel(i, title, note)
    ax.set_position([0.23, 0.19, 0.71, 0.62])
    ax.invert_yaxis()
    rect = ax.barh(names, vals, color=colors, height=0.62)
    ax.set_xlim(0, max(vals) * 1.19)
    ax.set_xticks([])
    ax.bar_label(rect, padding=6)


def render():
    flow(
        1,
        "Evidence detection protocol",
        [
            ("Document", "Date and BTC\nnumbered text"),
            ("Extraction", "One common\nevidence set"),
            ("Scoring", "Five separate\ncontexts"),
            ("Decision", "Evidence or NE\nreview if needed"),
        ],
        "Frozen P3 design   /   Inference disabled throughout this release.",
    )
    flow(
        2,
        "Contextual token check",
        [
            ("Template", "Native Qwen\nuser turn"),
            ("Prefix", "Assistant turn\nwith newline"),
            ("Append", "Check both\ncontinuations"),
            ("Token IDs", "A = 32   B = 33\nno separator"),
        ],
        "Every production prefix must pass again after evidence insertion.",
    )
    panel(
        3,
        "Tokens per answer label",
        "Uppercase with no additional separator   /   Blue is absence, green is presence.",
    )
    a = pd.read_csv(D / "tables/label_candidates.csv")
    a = a[(a.separator == "''") & a.labels.apply(lambda v: v == v.upper())]
    for j, c in enumerate([blue, teal]):
        ax.bar(
            np.arange(6) + 0.32 * (j - 0.5),
            a["n" + str(j)].astype(int),
            width=0.29,
            color=c,
        )
    ax.set_xticks(np.arange(6), a.labels, fontsize=8)
    ax.set_yticks([0, 1, 2])
    finish()
    panel(
        4,
        "Measured prompt lengths",
        "Twenty documents   /   Empty evidence arrays for the 100 P3 prefixes. Counts above bars.",
    )
    a = pd.read_csv(D / "tables/distribution.csv")[:4]
    for j, c in enumerate([blue, teal]):
        ax.bar_label(
            ax.bar(
                np.arange(4) + 0.32 * (j - 0.5),
                a.iloc[:, j + 1],
                width=0.29,
                color=c,
                label=["Extractor", "P3"][j],
            ),
            padding=2,
        )
    ax.set_ylim(0, 55)
    ax.set_xticks(np.arange(4), a.interval)
    ax.legend(frameon=False)
    finish()
    panel(
        5,
        "Conditional probability and margin",
        "Mathematical identity   /   A zero margin gives equal conditional probabilities.",
    )
    x = np.linspace(-8, 8, 200)
    ax.plot(x, 1 / (1 + np.exp(-x)), lw=3, color=teal)
    ax.scatter(0, 0.5, color=amber, zorder=3)
    ax.grid(alpha=0.15)
    ax.set_yticks([0, 0.5, 1])
    finish()
    panel(
        6,
        "Effect of a vocabulary restriction",
        "Synthetic illustration   /   After masking, only B remains admissible. Original scores cannot be recovered.",
    )
    ax.bar([0, 1, 2], [2, 3, 4], color=teal, width=0.6)
    ax.bar([5], [3], color=amber, width=0.6)
    for i in [4, 6]:
        ax.text(i, 0.5, "−∞", ha="center", color=amber, size=14)
    ax.set_xticks([0, 1, 2, 4, 5, 6], ["A", "B", "Other", "A", "B", "Other"])
    ax.text(1, 4.6, "Raw logits", ha="center")
    ax.text(5, 4.6, "After restriction", ha="center")
    ax.set_ylim(0, 5.5)
    finish()
    flow(
        7,
        "Authenticated local storage",
        [
            ("Record", "Strict schema\nprivate data"),
            ("Key", "HKDF-SHA256\nfresh salt"),
            ("Protection", "AES-256-GCM\nheader as AAD"),
            ("Commit", "Atomic link\nread and verify"),
        ],
        "Local POSIX journal   /   Independent external custody remains pending.",
    )
    flow(
        8,
        "Recovery after an interruption",
        [
            ("Read", "Ordered journal\nexpected anchor"),
            ("Verify", "Sequence, tags\nprevious digest"),
            ("Inspect", "Started without\na result"),
            ("Hold", "Unknown state\nnever retry"),
        ],
        "Synthetic recovery test   /   A trusted external anchor is required to detect suffix loss.",
    )
    flow(
        9,
        "Preventive spending control",
        [
            ("Elapsed", "Observed or\nclock estimate"),
            ("Next call", "Maximum time\nat known rate"),
            ("Reserve", "Three minutes\nfor shutdown"),
            ("Check", "Reject on risk\nor lost telemetry"),
        ],
        "Simulator only   /   No provider billing cap or shutdown API is assumed.",
    )
    a = pd.read_csv(D / "tables/gpu_budget_scenarios.csv").query("n==5")
    bar(
        10,
        "Projected A100 compute units",
        "Five documents   /   Dashed line marks the proposed seven-unit limit. No units authorized.",
        a.scenario,
        a.units.round(2),
        [teal] * 4 + [amber],
    )
    ax.axvline(7, ls="--", c=blue)
    finish()
    b = pd.read_csv(D / "tables/tests.csv")
    bar(
        11,
        "CPU tests by component",
        "65 passed   /   No failures or omissions. Test counts include 17 frozen E3.17 checks.",
        b.group.str.replace("test_", ""),
        b.passed,
        [grey] + [teal] * 5,
    )
    finish()
    panel(
        12,
        "Readiness of the pilot",
        "Green = CPU verified     Amber = runtime pending     Navy = execution locked",
    )
    ax.axis("off")
    rows = read("preflight_report.json")["checks"]
    for i, r in enumerate(rows):
        x = i % 5
        y = 4 - i // 5
        c = {"PASS": teal, "PENDING": amber, "BLOCKED": blue}[r["status"]]
        ax.add_patch(plt.Rectangle((x, y), 0.96, 0.88, color=c))
        ax.text(
            x + 0.48,
            y + 0.44,
            str(i + 1).zfill(2) + "  " + r["status"],
            fontsize=8,
            ha="center",
            va="center",
            color="white",
        )
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    finish()


if __name__ == "__main__":
    with PdfPages(D / "atlas.pdf") as atlas:
        render()
