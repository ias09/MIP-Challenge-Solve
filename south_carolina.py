import math
import gurobipy as gp
from gurobipy import GRB
import networkx as nx
import matplotlib.pyplot as plt

NAME = "South Carolina"
FILE = "south_carolina"
GROUPS = 7
LOWER = 657463
UPPER = 664070
ROOTS = ["S43", "S40"]

POPULATION = {"S1": 269291, "S2": 60158, "S3": 162233, "S4": 33062, "S5": 32062, "S6": 350209, "S7":
    34423, "S8": 24777, "S9": 177843, "S10": 28933, "S11": 136555, "S12": 136885, "S13":
    38892, "S14": 21090, "S15": 34971, "S16": 68681, "S17": 15987, "S18": 19220, "S19":
    92501, "S20": 107456, "S21": 46734, "S22": 10419, "S23": 22621, "S24": 15175, "S25":
    61697, "S26": 384504, "S27": 262391, "S28": 76652, "S29": 160099, "S30": 23956, "S31":
    19875, "S32": 33140, "S33": 37508, "S34": 226073, "S35": 26985, "S36": 28961, "S37":
    69661, "S38": 55342, "S39": 66537, "S40": 284307, "S41": 10233, "S42": 25417, "S43":
    451225, "S44": 187126, "S45": 119224, "S46": 74273}

LINES = [("S1", "S2"), ("S1", "S4"), ("S1", "S5"), ("S2", "S4"), ("S2", "S6"), ("S2", "S7"), ("S2",
    "S9"), ("S3", "S8"), ("S3", "S13"), ("S3", "S14"), ("S4", "S5"), ("S4", "S7"), ("S4",
    "S12"), ("S5", "S10"), ("S5", "S12"), ("S6", "S9"), ("S6", "S11"), ("S6", "S13"), ("S7",
    "S9"), ("S7", "S12"), ("S7", "S15"), ("S8", "S14"), ("S9", "S11"), ("S9", "S15"), ("S9",
    "S19"), ("S10", "S12"), ("S10", "S16"), ("S10", "S21"), ("S11", "S13"), ("S11", "S19"),
    ("S12", "S15"), ("S12", "S16"), ("S12", "S18"), ("S12", "S20"), ("S13", "S14"), ("S13",
    "S17"), ("S13", "S19"), ("S14", "S22"), ("S15", "S19"), ("S15", "S20"), ("S15", "S24"),
    ("S16", "S18"), ("S16", "S21"), ("S16", "S25"), ("S17", "S19"), ("S17", "S22"), ("S17",
    "S23"), ("S18", "S20"), ("S18", "S25"), ("S19", "S23"), ("S19", "S24"), ("S19", "S27"),
    ("S19", "S29"), ("S20", "S24"), ("S20", "S25"), ("S20", "S26"), ("S21", "S25"), ("S21",
    "S28"), ("S22", "S23"), ("S23", "S29"), ("S24", "S26"), ("S24", "S27"), ("S25", "S26"),
    ("S25", "S28"), ("S25", "S30"), ("S26", "S27"), ("S26", "S30"), ("S26", "S33"), ("S27",
    "S29"), ("S27", "S31"), ("S27", "S33"), ("S28", "S30"), ("S28", "S32"), ("S28", "S34"),
    ("S29", "S31"), ("S29", "S35"), ("S30", "S32"), ("S30", "S33"), ("S30", "S36"), ("S31",
    "S33"), ("S31", "S35"), ("S31", "S37"), ("S32", "S34"), ("S32", "S36"), ("S33", "S36"),
    ("S33", "S37"), ("S33", "S39"), ("S34", "S36"), ("S34", "S38"), ("S35", "S37"), ("S35",
    "S41"), ("S36", "S38"), ("S36", "S39"), ("S36", "S40"), ("S37", "S39"), ("S37", "S41"),
    ("S37", "S42"), ("S38", "S40"), ("S39", "S40"), ("S39", "S42"), ("S39", "S43"), ("S40",
    "S43"), ("S41", "S42"), ("S42", "S44"), ("S43", "S44"), ("S43", "S45"), ("S44", "S45"),
    ("S44", "S46"), ("S45", "S46")]

POSITION = {"S1": (1431, 85), "S2": (1190, 276), "S3": (466, 279), "S4": (1426, 288), "S5": (1587,
    335), "S6": (872, 384), "S7": (1287, 402), "S8": (248, 466), "S9": (1033, 466), "S10":
    (1980, 474), "S11": (812, 518), "S12": (1553, 540), "S13": (601, 544), "S14": (354,
    549), "S15": (1236, 650), "S16": (1874, 664), "S17": (515, 736), "S18": (1662, 765),
    "S19": (892, 802), "S20": (1482, 840), "S21": (2148, 870), "S22": (178, 874), "S23":
    (669, 908), "S24": (1233, 938), "S25": (1716, 1016), "S26": (1447, 1166), "S27": (1150,
    1210), "S28": (2145, 1240), "S29": (660, 1322), "S30": (1682, 1386), "S31": (1124,
    1510), "S32": (1833, 1514), "S33": (1402, 1551), "S34": (2128, 1640), "S35": (590,
    1678), "S36": (1701, 1718), "S37": (1228, 1801), "S38": (1866, 1851), "S39": (1481,
    1936), "S40": (1668, 2014), "S41": (946, 2018), "S42": (1304, 2058), "S43": (1548,
    2231), "S44": (1446, 2362), "S45": (1794, 2422), "S46": (1474, 2525)}

MAP_SIZE = (6.4, 7.6)
RESULT_SIZE = (6.4, 8.0)
RESULT_GRID = (2, 2)
RESULT_VIEW = (890, 2320, 760, 2530)
PANELS = [("Choice 1", {"blue": ["S43", "S39", "S37", "S31", "S36", "S30"], "red": ["S40", "S38",
    "S34", "S32"], "yellow": ["S28"]}), ("Choice 2", {"blue": ["S43", "S39", "S33", "S31",
    "S36", "S30", "S32"], "red": ["S40", "S38", "S34"], "yellow": ["S28"]}), ("Choice 3",
    {"blue": ["S43", "S39", "S33", "S30", "S25", "S31"], "red": ["S40", "S38", "S34", "S36",
    "S32"], "yellow": ["S28"]}), ("Choice 4", {"blue": ["S43", "S39", "S33", "S30", "S25",
    "S18"], "red": ["S40", "S38", "S34", "S36", "S32"], "yellow": ["S28"]})]
LEGEND = {
    "blue": "First group",
    "red": "Second group",
    "yellow": "Only way out",
}

COLOURS = {"blue": "#a9cdf2", "red": "#f5aaa3", "yellow": "#f8dc7c"}

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Liberation Serif", "TeX Gyre Termes"]
plt.rcParams["pdf.fonttype"] = 42

G = nx.Graph(LINES)


def total(counties):
    return sum(POPULATION[i] for i in counties)


def neighbours(piece):
    return set().union(*(G[i] for i in piece)).difference(piece)


def can_be_split(people):
    return math.ceil(people / UPPER) * LOWER <= people


def find_groups(roots, banned):
    model = gp.Model()
    model.Params.OutputFlag = 0
    model.Params.LazyConstraints = 1
    R = range(len(roots))
    x = model.addVars(POPULATION, R, vtype=GRB.BINARY)
    model.addConstrs(x.sum(i, "*") <= 1 for i in POPULATION)
    for r in R:
        people = gp.quicksum(POPULATION[i] * x[i, r] for i in POPULATION)
        model.addConstr(people >= LOWER)
        model.addConstr(people <= UPPER)
        model.addConstr(x[roots[r], r] == 1)
    for old in banned:
        inside = gp.quicksum(x[i, 0] for i in old)
        outside = gp.quicksum(x[i, 0] for i in POPULATION if i not in old)
        model.addConstr(inside + 1 <= len(old) + outside)

    def add_cuts(m, where):
        if where != GRB.Callback.MIPSOL:
            return
        value = m.cbGetSolution(x)
        used = set()
        for r in R:
            group = {i for i in POPULATION if value[i, r] > 0.5}
            used |= group
            for piece in nx.connected_components(G.subgraph(group)):
                if roots[r] not in piece:
                    border = gp.quicksum(x[j, r] for j in neighbours(piece))
                    for i in piece:
                        m.cbLazy(x[i, r] <= border)
        rest = set(POPULATION).difference(used)
        for piece in nx.connected_components(G.subgraph(rest)):
            if not can_be_split(total(piece)):
                border = neighbours(piece)
                taken = gp.quicksum(x[i, r] for i in border for r in R)
                freed = gp.quicksum(x[i, r] for i in piece for r in R)
                m.cbLazy(taken + 1 <= len(border) + freed)

    model.optimize(add_cuts)
    if model.Status == GRB.OPTIMAL:
        return [{i for i in POPULATION if x[i, r].X > 0.5} for r in R]
    if model.Status == GRB.INFEASIBLE:
        return None
    raise RuntimeError("Gurobi stopped before it reached an answer")


def list_choices(root):
    choices = []
    while True:
        answer = find_groups([root], choices)
        if answer is None:
            return choices
        choices.append(answer[0])


def draw(axis, colours, view):
    for a, b in LINES:
        axis.plot(*zip(POSITION[a], POSITION[b]), color="#777777", linewidth=0.9, zorder=1)
    for i, (px, py) in POSITION.items():
        box = dict(boxstyle="round,pad=0.18", facecolor=colours.get(i, "white"),
                   edgecolor="#777777", linewidth=0.5)
        axis.text(px, py, f"{i}\n{POPULATION[i]:,}", ha="center", va="center", fontsize=7,
                  linespacing=0.95, bbox=box, zorder=2, clip_on=True)
    xs, ys = zip(*POSITION.values())
    left, right, top, bottom = view or (min(xs), max(xs), min(ys), max(ys))
    mx, my = 0.05 * (right - left), 0.04 * (bottom - top)
    axis.set_xlim(left - mx, right + mx)
    axis.set_ylim(bottom + my, top - my)
    axis.axis("off")


def save_map():
    figure, axis = plt.subplots(figsize=MAP_SIZE)
    draw(axis, {}, None)
    figure.tight_layout(pad=0.2)
    figure.savefig(f"{FILE}_map.pdf")
    figure.savefig(f"{FILE}_map.png", dpi=300)


def save_result(panels):
    figure, axes = plt.subplots(*RESULT_GRID, figsize=RESULT_SIZE, squeeze=False)
    for axis, (title, parts) in zip(axes.flat, panels):
        colours = {i: COLOURS[c] for c, members in parts.items() for i in members}
        draw(axis, colours, RESULT_VIEW)
        axis.set_title(title, fontsize=11)
    marks = [plt.Line2D([], [], marker="s", linestyle="", markersize=9, label=text,
                        markerfacecolor=COLOURS[c], markeredgecolor="#777777")
             for c, text in LEGEND.items()]
    figure.legend(handles=marks, loc="lower center", ncol=len(marks), frameon=False, fontsize=10)
    figure.tight_layout(pad=0.4, rect=(0, 0.05, 1, 1))
    figure.savefig(f"{FILE}_result.pdf")
    figure.savefig(f"{FILE}_result.png", dpi=300)


def main():
    print(f"{NAME}: {GROUPS} groups, each from {LOWER:,} to {UPPER:,}")
    print(f"Counties: {len(POPULATION)}, lines: {len(LINES)}, people: {total(POPULATION):,}")
    groups = find_groups(ROOTS, [])
    panels = PANELS
    if groups is None:
        print(f"Groups for {', '.join(ROOTS)}: impossible")
    else:
        rest = set(POPULATION).difference(*groups)
        groups += [set(c) for c in nx.connected_components(G.subgraph(rest))]
        print("Groups found:")
        for g in groups:
            print(f"  {total(g):,}  {', '.join(i for i in POPULATION if i in g)}")
        panels = [("", dict(zip(LEGEND, groups)))]
    choices = list_choices(ROOTS[0])
    print(f"Possible groups for {ROOTS[0]}: {len(choices)}")
    for g in choices:
        print(f"  {total(g):,}  {', '.join(i for i in POPULATION if i in g)}")
    save_map()
    save_result(panels)
    plt.show()


main()