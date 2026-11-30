"""用项目原有 data_clean.csv 复算购买行为变化及 FineBI 验收样本。"""
from argparse import ArgumentParser
from collections import Counter
import csv
from datetime import datetime
from pathlib import Path

BASE = "2024-12-01"
CURRENT = "2024-12-02"
ACTIONS = ("pv", "fav", "cart", "buy")
QA_SLICES = (("2024-11-30", "1004"), ("2024-11-29", "1002"))


def calculate(source):
    days = {BASE: Counter(), CURRENT: Counter()}
    slices = {
        key: {action: set() for action in ACTIONS}
        for key in QA_SLICES
    }
    observed_dates = set()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"date", "category_id", "behavior_type", "user_id"}
        missing = required.difference(reader.fieldnames or ())
        if missing:
            raise ValueError("日志缺少字段：" + ", ".join(sorted(missing)))
        for row in reader:
            date = datetime.strptime(row["date"].strip().replace("/", "-"), "%Y-%m-%d").date().isoformat()
            observed_dates.add(date)
            category = row["category_id"]
            action = row["behavior_type"]
            if date in days and action == "buy":
                days[date][category] += 1
            key = (date, category)
            if key in slices and action in ACTIONS and row["user_id"]:
                slices[key][action].add(row["user_id"])

    if not {BASE, CURRENT}.issubset(observed_dates) or any(not any(actions.values()) for actions in slices.values()):
        raise ValueError("日志未覆盖下降比较日期或 FineBI 验收切片")
    before, after = days[BASE], days[CURRENT]
    changes = {
        category: after[category] - before[category]
        for category in before.keys() | after.keys()
    }
    counts = {
        key: [len(actions[action]) for action in ACTIONS]
        for key, actions in slices.items()
    }
    return sum(before.values()), sum(after.values()), changes, counts


def draw(path, font_path, start, end, changes):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import MaxNLocator

    font = FontProperties(fname=str(font_path))
    panel = "#F6F6F6"
    bar = "#FBAF57"
    values_color = "#976325"
    label_color = "#45515E"
    grid_color = "#D9D9D9"
    fig = plt.figure(figsize=(12.4, 4.8), facecolor="white")

    def dashboard_panel(bounds, title):
        x, y, width, height = bounds
        fig.patches.append(Rectangle((x, y), width, height, transform=fig.transFigure,
                                     facecolor=panel, edgecolor="none", zorder=-1))
        fig.patches.append(Rectangle((x + .012, y + height - .072), .003, .041,
                                     transform=fig.transFigure, facecolor="#6686AD",
                                     edgecolor="none"))
        fig.text(x + .024, y + height - .052, title, va="center",
                 fontproperties=font, fontsize=16, color="#303030")

    dashboard_panel((.018, .108, .39, .86), "全站购买行为次数")
    dashboard_panel((.421, .108, .561, .86), "各品类购买行为次数变化")
    left = fig.add_axes([.080, .225, .300, .592], facecolor=panel)
    right = fig.add_axes([.478, .225, .468, .592], facecolor=panel)
    for axis in (left, right):
        for spine in ("top", "right"):
            axis.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            axis.spines[spine].set_color("#CCCCCC")
        axis.tick_params(axis="both", length=0, labelsize=10, colors=label_color)
        axis.set_axisbelow(True)

    left.bar([0, 1], [start, end], color=bar, width=.43)
    left.set_xticks([0, 1])
    left.set_xticklabels([BASE[5:], CURRENT[5:]], fontproperties=font)
    left.set_xlim(-.55, 1.55)
    left.set_ylim(0, max(start, end) * 1.16)
    left.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    left.grid(axis="y", linestyle="--", color=grid_color, linewidth=.8)
    left.set_ylabel("购买行为次数（次）", fontproperties=font, color=label_color, fontsize=10)
    for pos, value in enumerate((start, end)):
        left.text(pos, value + max(start, end) * .025, str(value),
                  ha="center", va="bottom", color=values_color, fontsize=11)

    items = sorted(changes.items(), key=lambda entry: (entry[1], entry[0]))
    labels, values = zip(*items)
    positions = list(range(len(values)))
    right.barh(positions, values, height=.46, color=bar)
    right.set_yticks(positions)
    right.set_yticklabels(labels)
    right.invert_yaxis()
    right.set_xlim(min(values) - 4, max(values) + 4)
    right.xaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    right.grid(axis="x", linestyle="--", color=grid_color, linewidth=.8)
    right.axvline(0, color="#BFBFBF", linewidth=.9)
    right.set_xlabel("12 月 2 日减 12 月 1 日（次）", fontproperties=font,
                     color=label_color, fontsize=10, labelpad=6)
    for pos, value in enumerate(values):
        right.text(value - .5 if value < 0 else value + .35, pos,
                   "{:+}".format(value), va="center",
                   ha="right" if value < 0 else "left", fontsize=11, color=values_color)

    fig.text(.031, .045, "数据来源  data_clean.csv  |  2024-12-01 至 2024-12-02（北京时间）",
             fontproperties=font, color=label_color, fontsize=10)
    fig.savefig(str(path), dpi=142, facecolor="white")
    plt.close(fig)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="本地项目的 data_clean.csv")
    parser.add_argument("--chart", type=Path, help="可选，新建分析图 PNG")
    parser.add_argument("--font", type=Path, help="出图时可用的中文字体文件")
    args = parser.parse_args()
    start, end, changes, slices = calculate(args.source)
    total = end - start
    if total != sum(changes.values()):
        raise ValueError("品类差值之和与全站差值不一致")
    print("{}: {} 次 | {}: {} 次 | 净变化: {:+} 次".format(
        BASE, start, CURRENT, end, total))
    for category, change in sorted(changes.items(), key=lambda item: (item[1], item[0])):
        share = "{:+.2%}".format(change / total) if total else "不适用"
        print("{}  {:+} 次  净变化占比 {}".format(category, change, share))
    print("FineBI 验收列顺序：浏览 / 收藏 / 加购 / 购买（分别去重）")
    for (date, category), counts in slices.items():
        print("{} x {}: {}".format(date, category, " / ".join(map(str, counts))))
    if args.chart:
        if args.chart.suffix.lower() != ".png" or args.chart.exists():
            parser.error("--chart 需指定一个尚不存在的 PNG 文件")
        if not args.font or not args.font.is_file():
            parser.error("出图需通过 --font 提供可用的中文字体")
        if total >= 0 or len(changes) < 2:
            parser.error("此下降图需要两期总量下降且至少含两个品类")
        draw(args.chart, args.font, start, end, changes)


if __name__ == "__main__":
    main()


