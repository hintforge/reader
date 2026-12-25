"""Build a guide's live collectible map page from its config -> <guide>/artifacts/full_map.html

    python build_map.py <guide dir>                    # reads <guide>/extract_tools/collectible_map.json
    python build_map.py <guide dir> --out <page.html>  # write somewhere else (the picture path is made relative to it)

The page: the real map picture with pan and zoom, an icon of its own for every kind of item (icons.json), category chips, show all / hide all / hide taken / only taken, codes
on or off, search, and the item list beside the map. Clicking a dot only selects it and shows its entry; marking
happens only in the side panel (the "Mark taken" button and the list tick boxes), so a stray click while panning never
marks anything. The list is never rebuilt on zoom or pan, so it keeps its scroll. Each mark is kept in browser storage
and sent to the artifact launcher's save helper (tools/artifact-launcher/state_bridge.ps1), which writes the guide's
item_status.json; the page re-reads that file every 5 seconds and redraws only the marks, so a mark the reader writes
during play shows up on the second screen without a reload and without moving the map.

Runs: when the guide's CHECKPOINT.md has a `run:` line, the page is built for that run (its browser-storage key and
every save-helper request carry it). The reader rebuilds the page when the player starts or switches a run.

Read-only on the catalog and status files. Config reference: catalog_schema.md. Standard library only (Pillow, if
installed, is used only to check the picture size).
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import item_codes as ic  # noqa: E402

TEMPLATE = HERE / "map_page.html"
ICONS = HERE / "icons.json"


def icon_set(cats, lkind):
    """The icons this page uses and the credit line naming their authors. An unknown icon or shape name stops the build;
    a kind with no icon is named, because a plain circle leaves colour alone to tell kinds apart."""
    lib = json.loads(ICONS.read_text(encoding="utf-8"))["icons"]
    used = sorted({c["icon"] for c in cats if c["icon"]} | {k["icon"] for k in lkind.values() if k["icon"]})
    bad = [n for n in used if n not in lib]
    if bad:
        raise SystemExit("unknown icon in the config: %s. Icons in icons.json: %s" % (", ".join(bad), ", ".join(sorted(lib))))
    shapes = sorted({c["shape"] for c in cats} - {"circle", "square"})
    if shapes:
        raise SystemExit("unknown shape in the config: %s (circle or square)" % ", ".join(shapes))
    plain = [c["cat"] for c in cats if not c["icon"]] + [k["title"] for k in lkind.values() if not k["icon"]]
    if plain:
        print("WARNING: no icon set for: %s. Give each kind its own `icon` (catalog_schema.md, Icons)" % ", ".join(plain))
    by_look = {}
    for c in cats:
        if c["icon"]:
            by_look.setdefault((c["icon"], c["shape"]), []).append(c["cat"])
    for k in lkind.values():
        if k["icon"]:
            by_look.setdefault((k["icon"], "diamond"), []).append(k["title"])
    for (n, _), who in by_look.items():
        if len(who) > 1:
            print("WARNING: %s all use the icon %s" % (", ".join(who), n))
    names = sorted({lib[n]["author"] for n in used})
    who = " and ".join(filter(None, [", ".join(names[:-1]), names[-1]])) if names else ""
    credit = (' Marker icons: %s, <a href="https://game-icons.net" target="_blank" rel="noopener">game-icons.net</a>, '
              '<a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>, recoloured.' % who) if used else ""
    return {n: lib[n]["d"] for n in used}, credit


def landmarks(cfg):
    """Named places drawn as diamonds (fast-travel points, bases, sites). Source: a MapGenie location dump, which is the
    same file the item catalog was built from; each configured MapGenie category id becomes one kind."""
    L = cfg.get("landmarks")
    if not L:
        return [], {}
    kinds = {str(k["id"]): k for k in L["kinds"]}
    det = L.get("detail")
    out = []
    for x in json.load(open(ic.gpath(cfg, L["file"]), encoding="utf-8"))["locations"]:
        k = kinds.get(str(x["category_id"]))
        if not k:
            continue
        lng, lat = float(x["longitude"]), float(x["latitude"])
        desc = re.sub(r"\*\*|\[|\]\([^)]*\)", "", (x.get("description") or "")).strip()
        detail = ""
        if det:
            m = re.search(det["regex"], desc)
            if m and int(m.group(1)):
                w = det.get("word")
                word = (w["then"] if w["contains"] in desc.lower() else w["else"]) if w else ""
                detail = det["template"].format(n=int(m.group(1)), word=word)
        px, py = ic.to_px(cfg, lng, lat)
        row = dict(name=x["title"], kind=k["kind"], x=round(px, 1), y=round(py, 1), detail=detail)
        if cfg.get("grid"):
            row["cell"] = ic.cell(cfg, lng, lat)
        out.append(row)
    lkind = {k["kind"]: dict(label=k["label"], letter=k["letter"], fill=k["fill"], txt=k["txt"], title=k["title"],
                             icon=k.get("icon", "")) for k in L["kinds"]}
    return out, lkind


def grid_lines(cfg):
    g = cfg.get("grid")
    if not g:
        return None
    s = -1 if ic.y_up(cfg) else 1
    P = lambda a, b: list(ic.to_px(cfg, a, b))
    xs = [g["x0"] + k * g["cell"] for k in range(len(g["cols"]) + 1)]
    ys = [g["y0"] + s * k * g["cell"] for k in range(g["rows"] + 1)]
    return dict(
        labels=g["cols"],
        v=[[P(x, ys[0]), P(x, ys[-1])] for x in xs],
        h=[[P(xs[0], y), P(xs[-1], y)] for y in ys],
        cols=[P(xs[k] + g["cell"] / 2, ys[0]) for k in range(len(g["cols"]))],
        rows=[P(xs[0], ys[k] + s * g["cell"] / 2) for k in range(g["rows"])],
    )


def view_box(cfg, spec, grid, data, size):
    if spec == "image":
        return [0, 0, size[0], size[1]]
    if "grid_pad" in spec:
        p = spec["grid_pad"]
        (gx0, gy0), (gx1, gy1) = grid["v"][0][0], grid["v"][-1][1]
        return [gx0 - p, gy0 - p, gx1 - gx0 + 2 * p, gy1 - gy0 + 2 * p]
    if "items_pad" in spec:
        p = spec["items_pad"]
        xs = [d["x"] for d in data if d["x"] is not None]
        ys = [d["y"] for d in data if d["y"] is not None]
        if not xs or not ys:   # no item has a map spot yet: show the whole picture
            return [0, 0, size[0], size[1]]
        return [min(xs) - p, min(ys) - p, max(xs) - min(xs) + 2 * p, max(ys) - min(ys) + 2 * p]
    x0, y0, x1, y1 = spec["coords"]
    a, b = ic.to_px(cfg, x0, y0)
    c, d = ic.to_px(cfg, x1, y1)
    return [a, b, c - a, d - b]


def live_run(guide_dir):
    """The guide's current run: the first `run:` line of its CHECKPOINT.md, or "" when there is none (a guide without
    runs). The save helper reads the same line and refuses a page built for another run."""
    cp = Path(guide_dir) / "CHECKPOINT.md"
    if not cp.exists():
        return ""
    m = re.search(r"^run:[ \t]*(.*?)[ \t]*$", cp.read_text(encoding="utf-8", errors="replace"), re.M)
    return m.group(1) if m else ""


RUN_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
DEVICE_RE = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)


def run_status(cfg, run):
    """The status file the page reads: `runs/<run>/<status>` for a guide on a named run (the save helper writes the
    same file), the configured file itself for a guide without runs."""
    if not run:
        return cfg["status"]
    if not RUN_NAME_RE.match(run) or DEVICE_RE.match(run):
        raise SystemExit("run name %r in CHECKPOINT.md is not a usable run name (a switch in progress, or not 1-32 "
                         "letters, digits, - or _, or a Windows device name); finish the switch first" % run)
    return "runs/%s/%s" % (run, cfg["status"])


def build(cfg, out=None):
    cfg = dict(cfg, status=run_status(cfg, live_run(cfg["_guide"])))
    items, st = ic.load(cfg)
    guide_text = ic.guide_entries(cfg, {i["code"] for i in items})
    data = []
    for i in items:
        row = {k: v for k, v in i.items() if k != "category"}
        if row["x"] is not None:
            px, py = ic.to_px(cfg, row["x"], row["y"])
            row["x"], row["y"] = round(px, 1), round(py, 1)
        row.update(guide_text.get(i["code"], {}))
        data.append(row)
    cats = ic.chips(cfg, {d["cat"] for d in data})
    land, lkind = landmarks(cfg)
    icons, icon_credit = icon_set(cats, lkind)
    grid = grid_lines(cfg)
    im = cfg["image"]
    size = im["size"]
    img_path = ic.gpath(cfg, im["file"])
    try:
        from PIL import Image
        if not img_path.exists():
            print("WARNING: map picture missing: %s (the page will say so instead of showing a map)" % img_path)
        else:
            real = list(Image.open(img_path).size)
            if real != list(size):
                print("WARNING: %s is %s, config says %s" % (img_path.name, real, size))
    except ImportError:
        pass
    out = Path(out).resolve() if out else ic.gpath(cfg, cfg.get("out", "artifacts/full_map.html"))
    href = Path(os.path.relpath(img_path, out.parent)).as_posix()
    views = [dict(label=v["label"], box=view_box(cfg, v["box"], grid, data, size)) for v in cfg["views"]]
    start = next(v["box"] for v in views if v["label"] == cfg.get("start_view", views[0]["label"]))
    t = cfg.get("text", {})
    run = live_run(cfg["_guide"])
    # Each run keeps its own browser marks; a guide without runs keeps the plain key it always had.
    skey = cfg["storage_key"] + ("@run:" + run if run else "")
    # The save helper is told the page's path under artifacts/ ("maps/full_map.html"), the same name the guide's
    # artifacts.json declares it by; a page built outside artifacts/ sends its file name.
    try:
        art = out.relative_to(ic.gpath(cfg, "artifacts")).as_posix()
    except ValueError:
        art = out.name
    opt = dict(guide=cfg["guide"], artifact=art, storageKey=skey, run=run, rowmax=cfg.get("row_text_max", 0),
               detailWhere=cfg.get("detail_shows_where", True),
               whereLabel={c["category"]: c["where_label"] for c in cfg["categories"] if c.get("where_label")},
               noteLabel=cfg.get("guide_entries", {}).get("notes", {}).get("label", "How to find it"),
               sourceLink=t.get("source_link", ""), asOf=st.get("as_of", ""))
    if cfg.get("effects"):
        opt["effects"] = cfg["effects"]
    sty = cfg.get("style", {})
    rep = {
        "__TITLE__": t.get("title", "Collectible map"), "__SUBTITLE__": t.get("subtitle", ""), "__CREDIT__": t.get("credit", "") + icon_credit,
        "__SIDEW__": str(sty.get("sidebar_width", 340)), "__MAPBG__": sty.get("map_bg", "#161f2b"), "__CODEW__": str(sty.get("code_min_width", 38)),
        "__CATS__": json.dumps(cats), "__ICONS__": json.dumps(icons), "__ITEMS__": json.dumps(data, ensure_ascii=False),
        "__LAND__": json.dumps(land, ensure_ascii=False), "__LKIND__": json.dumps(lkind), "__GRID__": json.dumps(grid),
        "__IMG__": href, "__IMGSIZE__": json.dumps(size), "__VIEWS__": json.dumps(views), "__START__": json.dumps(start),
        "__ZOOM__": json.dumps(cfg.get("zoom_limits", [140, 7000])), "__OPT__": json.dumps(opt, ensure_ascii=False),
        "__ASOF__": st.get("as_of", ""), "__NTAKEN__": str(sum(1 for d in data if d["taken"])),
    }
    html = TEMPLATE.read_text(encoding="utf-8")
    html = re.sub("|".join(re.escape(k) for k in rep), lambda m: rep[m.group(0)], html)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("items:", len(data), "on map:", sum(1 for d in data if d["x"] is not None), "taken:", sum(1 for d in data if d["taken"]),
          ("run: " + run) if run else "", "->", out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("guide")
    ap.add_argument("--config")
    ap.add_argument("--out")
    a = ap.parse_args()
    build(ic.load_config(a.guide, a.config), a.out)


if __name__ == "__main__":
    main()
