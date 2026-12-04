from __future__ import annotations

import json
from math import hypot
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches


ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "05_meta_analysis" / "statistics_summary_20260704.json"
BOX_PAD = 0.010
CONNECTOR_GAP = 0.005
OUT_DIRS = [
    ROOT / "generated_figures" / "nature_style",
    ROOT / "generated_figures" / "revised",
]


def configure() -> None:
    mpl.rcParams.update(
        {
            "figure.dpi": 160,
            "savefig.dpi": 600,
            "savefig.bbox": "tight",
            "font.family": "DejaVu Sans",
            "font.size": 7.8,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


PRISMA_COUNTS = ROOT / "02_screening" / "prisma_2020_counts_20261205.json"


def load_counts() -> dict:
    """PRISMA 2020 counts produced by 06_code/audit_study_selection_20261205.py."""
    return json.loads(PRISMA_COUNTS.read_text(encoding="utf-8"))


def box(ax, x: float, y: float, w: float, h: float, text: str, face: str = "#FFFFFF", edge: str = "#2F3A45", fs: float = 6.5) -> None:
    rect = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad={BOX_PAD},rounding_size=0.010",
        linewidth=0.9,
        edgecolor=edge,
        facecolor=face,
    )
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#111827", linespacing=1.13)


def arrow(ax, start: tuple[float, float], end: tuple[float, float], linestyle: str = "-") -> None:
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = hypot(dx, dy)
    inset = (BOX_PAD + CONNECTOR_GAP) / distance
    tail = (start[0] + dx * inset, start[1] + dy * inset)
    tip = (end[0] - dx * inset, end[1] - dy * inset)
    ax.annotate(
        "",
        xy=tip,
        xytext=tail,
        arrowprops=dict(arrowstyle="-|>", linestyle=linestyle, lw=0.85, color="#4B5563", shrinkA=0, shrinkB=0),
    )


def label_band(ax, y0: float, y1: float, text: str) -> None:
    ax.text(0.022, (y0 + y1) / 2, text, ha="center", va="center", rotation=90, fontsize=7.2, color="#374151")
    ax.plot([0.045, 0.045], [y0, y1], color="#CBD5E1", lw=1.0)


def draw() -> plt.Figure:
    c = load_counts()
    fig, ax = plt.subplots(figsize=(7.2, 6.9))
    ax.set_axis_off()
    ax.set_xlim(0, 1.01)
    ax.set_ylim(-0.005, 1)

    xl, wl = 0.07, 0.33           # databases: main boxes
    xr, wr = 0.435, 0.30          # databases: side boxes
    xo, wo = 0.775, 0.215         # other methods
    Y = {"id": (0.825, 0.095), "scr": (0.700, 0.085), "sought": (0.585, 0.075),
         "assess": (0.455, 0.075), "excl": (0.445, 0.105), "ns": (0.335, 0.075),
         "inc": (0.215, 0.080), "meta": (0.105, 0.065)}

    ax.text(0.5, 0.995, "PRISMA 2020 flow diagram", ha="center", va="top", fontsize=8.6, color="#111827")
    ax.text((xl + xr + wr) / 2, 0.945, "Identification of studies via databases", ha="center", va="center",
            fontsize=7.2, color="#1F2937", weight="bold")
    ax.text(xo + wo / 2, 0.945, "Via other methods", ha="center", va="center",
            fontsize=7.2, color="#1F2937", weight="bold")
    label_band(ax, Y["id"][0], Y["id"][0] + Y["id"][1], "Identification")
    label_band(ax, Y["ns"][0], Y["scr"][0] + Y["scr"][1], "Screening")
    label_band(ax, Y["meta"][0], Y["inc"][0] + Y["inc"][1], "Included")

    def B(key, x, w, text, **kw):
        y, h = Y[key]
        box(ax, x, y, w, h, text, **kw)

    db = c["databases"]
    B("id", xl, wl, f"Records identified from databases\n(n = {c['records_identified']:,})\n"
      f"IEEE Xplore {db['IEEE Xplore']}; Web of Science {db['Web of Science']};\n"
      f"Scopus {db['Scopus']}; PubMed {db['PubMed']}", face="#F8FAFC")
    B("id", xr, wr, f"Records removed before screening:\nduplicate records (n = {c['duplicates_removed']:,})", face="#F8FAFC")
    B("scr", xl, wl, f"Records screened\n(n = {c['records_screened']:,})")
    n_re = len(c["title_abstract_exclusions_reinstated_at_full_text"])
    B("scr", xr, wr, f"Records excluded\n(n = {c['records_excluded_title_abstract']:,})\n"
      f"{n_re} later included after a\nfull-text check$^{{a}}$")
    B("sought", xl, wl, f"Reports sought for retrieval\n(n = {c['reports_sought']:,})")
    nr = c["reports_not_retrieved_reasons"]
    no_access = nr.get("subscription access unavailable", 0) + nr.get("full text not obtained during the project", 0)
    B("sought", xr, wr, f"Reports not retrieved (n = {c['reports_not_retrieved']:,})\n"
      f"full text not obtained {no_access};\nstored file was another paper {nr.get('stored file was a different paper', 0)}")
    B("assess", xl, wl, f"Reports assessed for eligibility\n(n = {c['reports_assessed']:,})")
    r = c["reports_excluded_reasons"]
    B("excl", xr, wr, f"Reports excluded (n = {c['reports_excluded_full_text']})$^{{b}}$\n"
      f"subject-dependent only {r.get('subject-dependent-only', 0)}; off-task {r.get('off-task', 0)};\n"
      f"insufficient information {r.get('insufficient-info', 0)}; not EEG {r.get('not-eeg', 0)};\n"
      f"non-primary study {r.get('non-primary-study', 0)};\nno subject separation {r.get('no-subject-separation', 0)}", fs=6.2)
    B("ns", xr, wr, f"Eligible reports not synthesized\n(n = {c['eligible_reports_not_synthesized']})$^{{b}}$",
      face="#FEF9C3", edge="#A16207")

    src = c["other_methods_sources"]
    n_pdf = src.get("authors' or user-supplied PDF collection", 0)
    B("id", xo, wo, f"Studies identified via other\nmethods (n = {c['other_methods_studies']}): arXiv or\n"
      f"web search {src.get('arXiv / web search', 0)}; author or user\nPDFs {n_pdf}; Europe PMC {src.get('Europe PMC full-text search', 0)}",
      face="#F8FAFC", fs=5.8)
    B("assess", xo, wo, f"Reports assessed for\neligibility (n = {c['other_methods_studies']})$^{{c}}$")
    B("inc", xl, xo + wo - xl,
      f"Studies included in the qualitative synthesis (n = {c['studies_included_qualitative']}; result rows = {c['result_rows_qualitative']})\n"
      f"databases {c['reports_assessed_before_freeze_and_included']} + {n_re}$^{{a}}$; other methods {c['other_methods_studies']}",
      face="#F0FDF4", edge="#527A57")
    B("meta", xl, xo + wo - xl,
      f"Studies included in the meta-analysis\n(n = {c['studies_meta_eligible']}; result rows = {c['rows_meta_eligible']})",
      face="#EFF6FF", edge="#3B6E8F")

    def top(k): return Y[k][0] + Y[k][1]
    def mid_y(k): return Y[k][0] + Y[k][1] / 2
    cx, co = xl + wl / 2, xo + wo / 2
    for k in ("id", "scr", "sought"):
        arrow(ax, (xl + wl, mid_y(k)), (xr, mid_y(k)))
    arrow(ax, (cx, Y["id"][0]), (cx, top("scr")))
    arrow(ax, (cx, Y["scr"][0]), (cx, top("sought")))
    arrow(ax, (cx, Y["sought"][0]), (cx, top("assess")))
    arrow(ax, (xl + wl, mid_y("assess")), (xr, mid_y("assess")))
    arrow(ax, (xl + wl - 0.03, Y["assess"][0]), (xr, mid_y("ns")))
    arrow(ax, (cx, Y["assess"][0]), (cx, top("inc")))
    arrow(ax, (co, Y["id"][0]), (co, top("assess")))
    arrow(ax, (co, Y["assess"][0]), (co, top("inc")))
    arrow(ax, (cx, Y["inc"][0]), (cx, top("meta")))

    notes = (
        f"$^{{a}}$ Excluded at title/abstract screening and included after a full-text check.\n"
        f"$^{{b}}$ {c['reports_assessed_in_post_freeze_audit']} of the {c['reports_assessed']} reports were retrieved but not assessed before the July 2026 extraction freeze. "
        f"The December 2026 audit assessed them\n    against I1-I5/E1-E7: {c['reports_excluded_full_text']} were excluded and "
        f"{c['eligible_reports_not_synthesized']} met the criteria but were not extracted or pooled (listed in the supplement).\n"
        f"$^{{c}}$ {c['other_methods_abstract_only']} were assessed from the abstract only and are used narratively."
    )
    ax.text(xl - 0.02, 0.0, notes, ha="left", va="bottom", fontsize=5.8, color="#374151", linespacing=1.3)
    return fig


def main() -> None:
    configure()
    fig = draw()
    for out in OUT_DIRS:
        out.mkdir(parents=True, exist_ok=True)
        for name in ("fig1_prisma_flow", "fig1_prisma_flow_common_prisma", "fig1_prisma_flow_prisma_wrapped"):
            fig.savefig(out / f"{name}.png", bbox_inches="tight", pad_inches=0.02)
            fig.savefig(out / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
            fig.savefig(out / f"{name}.svg", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


if __name__ == "__main__":
    main()
