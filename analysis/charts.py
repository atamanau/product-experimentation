"""Figures for the course card report, using the runner's unrounded estimates."""

from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter


INK, TEAL, PLUM, GRID = "#152C43", "#006C65", "#903C69", "#DDE6EC"


def canvas(title, subtitle, footer):
    fig = Figure(figsize=(10.5, 4.9), facecolor="white")
    fig.text(.04, .89, title, fontsize=16, weight="bold", color=INK)
    fig.text(.04, .81, subtitle, fontsize=11, color=INK)
    fig.text(.04, .045, footer, fontsize=10, color=INK)
    ax = fig.subplots()
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=9, labelsize=10, colors=INK)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID)
    return fig, ax


def render(effects, devices, folder):
    folder.mkdir(parents=True, exist_ok=True)
    fig, ax = canvas("Course card clicks and seven-day outcomes",
                     "Share of assigned learners with each recorded action or outcome within seven days.",
                     "B minus A is shown in percentage points. Learners can count in more than one row.")
    fig.subplots_adjust(left=.245, right=.80, top=.70, bottom=.19)
    labels = {"resume_click": "Clicked Resume", "outline_click": "Clicked Course outline",
              "resources_click": "Clicked Resources", "completed": "Finished the lesson",
              "opened_resource": "Opened a resource"}
    positions = [0, 1, 2, 3.5, 4.5]
    ax.set_yticks(positions, labels.values())
    ax.set_ylim(5.1, -.6)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.axhline(2.75, lw=1, color=GRID)
    for y, metric in zip(positions, labels, strict=True):
        row = effects[metric]
        ax.barh(y-.18, row["A"], height=.3, color=INK)
        ax.barh(y+.18, row["B"], height=.3, color=TEAL)
        for variant, offset, colour in [("A", -.18, INK), ("B", .18, TEAL)]:
            ax.text(row[variant]+1, y+offset, f"{row[variant]:.2f}%", va="center", color=colour, fontsize=10)
        ax.text(1.17, y, f"{row['difference_pp']:+.2f}", transform=ax.get_yaxis_transform(),
                color=INK, ha="right", va="center", weight="bold", fontsize=11)
    ax.set_xlim(0, max(max(effects[k]["A"], effects[k]["B"]) for k in labels) + 10)
    ax.text(0, 1.06, "A   Equal links", transform=ax.transAxes, color=INK, weight="bold")
    ax.text(.36, 1.06, "B   Resume button", transform=ax.transAxes, color=TEAL, weight="bold")
    ax.text(1.17, 1.06, "B minus A", transform=ax.transAxes, ha="right", color=INK, weight="bold")
    fig.savefig(folder / "outcomes.png", dpi=150)

    fig, ax = canvas("Resource access by device at assignment",
                     "Difference in the share opening a file within seven days, B minus A (percentage points).",
                     "The rollout rule applies to all learners. Device comparisons are exploratory.")
    fig.subplots_adjust(left=.20, right=.84, top=.69, bottom=.19)
    rows = [effects["opened_resource"], devices["desktop"]["opened_resource"], devices["mobile"]["opened_resource"]]
    ax.set_yticks([0, 1, 2], ["All learners", "Desktop", "Mobile"])
    ax.set_ylim(2.55, -.55)
    ax.set_xlim(min(-1, *(r["lower_pp"] for r in rows)) - .5, max(0, *(r["difference_pp"] for r in rows)) + .3)
    ax.axvline(-1, color=PLUM, ls="--", lw=1.6)
    ax.axvline(0, color=INK, lw=1)
    ax.text(0, 1.05, "Left mark: one-sided 95% lower bound", transform=ax.transAxes, color=TEAL)
    ax.text(1, 1.05, "Dashed line: -1 pp limit", transform=ax.transAxes, color=PLUM, ha="right", weight="bold")
    ax.text(1.04, 1.05, "Estimate", transform=ax.transAxes, color=INK, weight="bold")
    for i, row in enumerate(rows):
        low, point = row["lower_pp"], row["difference_pp"]
        ax.hlines(i, low, point, color=TEAL, lw=2)
        ax.plot(low, i, "|", color=TEAL, ms=16, mew=2)
        ax.plot(point, i, "o", color=TEAL, ms=9)
        ax.text(1.04, i, f"{point:+.2f}", transform=ax.get_yaxis_transform(), color=INK, va="center", weight="bold")
    fig.savefig(folder / "resources.png", dpi=150)
