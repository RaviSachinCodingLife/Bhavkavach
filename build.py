"""Creates data CSVs, the Power BI project (PBIP) and the preview image."""
import base64, json, shutil, zlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from backend.core import *

raw = make_raw(); df = clean(raw); data, metrics, imp = train(df)
(ROOT/"data").mkdir(exist_ok=True); (ROOT/"assets").mkdir(exist_ok=True)
raw.to_csv(ROOT/"data/raw_synthetic.csv", index=False); df.to_csv(ROOT/"data/clean.csv", index=False)
out = ROOT/"powerbi"; shutil.rmtree(out, ignore_errors=True)

def put(path, content):
    p = out/path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content if isinstance(content, str) else json.dumps(content, indent=2), encoding="utf-8")
S = "https://developer.microsoft.com/json-schemas/fabric/"
R, M = "BhavKavach.Report/", "BhavKavach.SemanticModel/"
put("BhavKavach.pbip", {"$schema": S+"pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": "BhavKavach.Report"}}], "settings": {"enableAutoRecovery": True}})
put(R+"definition.pbir", {"$schema": S+"item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": "../BhavKavach.SemanticModel"}}})
put(R+"definition/version.json", {"$schema": S+"item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
put(R+"definition/report.json", {"$schema": S+"item/report/definition/report/1.0.0/schema.json",
  "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"},
                      "customTheme": {"name": "bhav.json", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
  "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "bhav.json", "path": "bhav.json", "type": "CustomTheme"}, {"name": "bg.png", "path": "bg.png", "type": "Image"}]}]})
solid = lambda c, a: [{"show": True, "color": {"solid": {"color": c}}, "transparency": a}]
put(R+"StaticResources/RegisteredResources/bhav.json", {"name": "bhav.json", "dataColors": [CYAN, PINK, LIME, VIOLET], "background": BG, "foreground": TXT, "tableAccent": CYAN,
  "textClasses": {k: {"color": TXT} for k in ["label","callout","title","header"]},
  "visualStyles": {"*": {"*": {"background": solid(CARD, 0), "border": [{"show": True, "color": {"solid": {"color": EDGE}}, "radius": 16}]}},
                   "page": {"*": {"background": solid(BG, 0)}}}})
put(R+"definition/pages/pages.json", {"$schema": S+"item/report/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": ["main", "compare", "alerts"], "activePageName": "main"})

def lit(v): return {"expr": {"Literal": {"Value": v}}}
def field(name, measure=False):
    return {"field": {("Measure" if measure else "Column"): {"Expression": {"SourceRef": {"Entity": "Prices"}}, "Property": name}}, "queryRef": "Prices."+name}
def visual(name, kind, x, y, w, h, page="main", **roles):
    put(f"{R}definition/pages/{page}/visuals/{name}/visual.json", {"$schema": S+"item/report/definition/visualContainer/1.0.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": 0},
        "visual": {"visualType": kind, **({"query": {"queryState": {k: {"projections": v} for k, v in roles.items()}}} if roles else {})}})
from matplotlib.figure import Figure
from matplotlib.patches import Polygon, Rectangle
bg = Figure(figsize=(12.8, 7.2), dpi=100, facecolor=BG); ax = bg.add_axes([0,0,1,1]); ax.set_xlim(0,1280); ax.set_ylim(720,0); ax.axis("off")
ax.add_patch(Rectangle((0,0), 1280, 72, color="#052E1F"))
for cx, cy, r in [(1240,720,260), (0,720,180)]: ax.add_patch(plt.Circle((cx,cy), r, color="#10B981", alpha=.10))
ax.add_patch(Polygon([(40,12),(62,21),(60,45),(40,61),(20,45),(18,21)], color="#10B981"))
ax.plot([27,36,42,54], [44,34,40,24], color="white", lw=3)
ax.text(76, 37, "BhavKavach", color="white", fontsize=19, fontweight="bold", va="center")
ax.text(260, 39, "Mandi price-shock intelligence", color="#A7F3D0", fontsize=11, va="center")
bg.savefig(out/R/"StaticResources/RegisteredResources/bg.png")
for pid, title in [("main", "Dashboard"), ("compare", "Mandi Compare"), ("alerts", "Price Alerts")]:
    put(f"{R}definition/pages/{pid}/page.json", {"$schema": S+"item/report/definition/page/1.0.0/schema.json", "name": pid, "displayName": title, "displayOption": "FitToPage", "height": 720, "width": 1280, "objects": {"background": [{"properties": {"image": {"image": {"name": lit("'bg.png'"), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": "bg.png"}}}, "scaling": lit("'Fit'")}}, "transparency": lit("0D")}}]}})
    visual("nav", "pageNavigator", 640, 14, 620, 44, pid)
    visual("crop", "slicer", 20, 85, 300, 90, pid, Values=[field("Commodity")])
    visual("market", "slicer", 335, 85, 300, 90, pid, Values=[field("Market")])
    for i, m in enumerate(["Avg Price", "Shock Rate", "Unusual Days"]):
        visual(f"card{i}", "card", 650+i*205, 85, 195, 90, pid, Values=[field(m, True)])
visual("trend", "lineChart", 20, 190, 1240, 515, "main", Category=[field("Date")], Y=[field("Avg Price", True)])
visual("price", "clusteredBarChart", 20, 190, 615, 515, "compare", Category=[field("Market")], Y=[field("Avg Price", True)])
visual("risk", "clusteredColumnChart", 645, 190, 615, 515, "compare", Category=[field("Market")], Y=[field("Avg Risk", True)])
visual("table", "tableEx", 20, 190, 1240, 515, "alerts", Values=[field("Market"), field("Commodity"), field("Avg Price", True), field("Avg Risk", True), field("Unusual Days", True)])

cols = {"Date": ("dateTime", "type date"), "Market": ("string", "type text"), "Commodity": ("string", "type text"), "Price": ("double", "type number"),
        "Arrival": ("double", "type number"), "Risk": ("double", "type number"), "Anomaly": ("int64", "Int64.Type"), "Shock": ("double", "type nullable number")}
rows = [[r.Date.strftime("%Y-%m-%d"), r.Market, r.Commodity, float(r.Price), float(r.Arrival), round(float(r.Risk), 4), int(r.Anomaly), None if pd.isna(r.Shock) else int(r.Shock)] for r in data.itertuples()]
z = zlib.compressobj(9, zlib.DEFLATED, -15)
blob = base64.b64encode(z.compress(json.dumps(rows).encode()) + z.flush()).decode()
names = ", ".join(f'"{c}"' for c in cols)
types = ", ".join(f'{{"{c}", {t[1]}}}' for c, t in cols.items())
t = "table Prices\n"
for c, (kind, _) in cols.items():
    t += f"\n\tcolumn {c}\n\t\tdataType: {kind}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n"
for n, dax, fmt in [("Avg Price", "AVERAGE(Prices[Price])", "#,0"), ("Shock Rate", "AVERAGE(Prices[Shock])", "0.0%"), ("Avg Risk", "AVERAGE(Prices[Risk])", "0.0%"), ("Unusual Days", "SUM(Prices[Anomaly])", "#,0")]:
    t += f"\n\tmeasure '{n}' = {dax}\n\t\tformatString: {fmt}\n"
t += f'''
\tpartition Prices = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Rows = Json.Document(Binary.Decompress(Binary.FromText("{blob}", BinaryEncoding.Base64), Compression.Deflate)),
\t\t\t\t    Source = Table.FromRows(Rows, {{{names}}}),
\t\t\t\t    Typed = Table.TransformColumnTypes(Source, {{{types}}}, "en-US")
\t\t\t\tin
\t\t\t\t    Typed
'''
put(M+"definition/tables/Prices.tmdl", t)
put(M+"definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
put(M+"definition/model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\nref table Prices\n")
put(M+"definition.pbism", {"version": "4.2", "settings": {}})

plt.rcParams.update({"text.color": TXT, "xtick.color": TXT, "ytick.color": TXT, "axes.facecolor": CARD, "axes.edgecolor": EDGE})
fig = plt.figure(figsize=(9, 4.4), facecolor=BG, layout="constrained"); g = fig.add_gridspec(3, 3, height_ratios=[.6, 2, 1.6])
for i, (label, val, col) in enumerate([("Avg Price", f"{data.Price.mean():,.0f}", CYAN), ("Shock Rate", f"{data.Shock.mean():.1%}", PINK), ("Unusual Days", f"{data.Anomaly.sum():,}", LIME)]):
    a = fig.add_subplot(g[0, i]); a.set_xticks([]); a.set_yticks([]); a.text(.5, .5, f"{label}: {val}", ha="center", va="center", color=col, fontsize=13)
a = fig.add_subplot(g[1, :]); a.plot(data.groupby("Date").Price.mean(), color=CYAN); a.set_title("Avg price by date (design preview)")
a = fig.add_subplot(g[2, :2]); data.groupby("Market").Price.mean().plot.bar(ax=a, color=VIOLET, rot=0); a.set_xlabel("")
a = fig.add_subplot(g[2, 2]); data.groupby("Commodity").Risk.mean().plot.bar(ax=a, color=PINK, rot=0); a.set_xlabel("")
fig.savefig(ROOT/"assets/preview.png", dpi=110)
shutil.make_archive(str(ROOT/"assets/BhavKavach_PowerBI"), "zip", out)
print({k: round(float(v), 3) for k, v in metrics.items()})
