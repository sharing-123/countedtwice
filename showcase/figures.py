"""Draw the small figures in the README from docs/evidence.json, once for each GitHub theme."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
evidence = json.loads((ROOT / "docs/evidence.json").read_text(encoding="utf8"))
SANS = "Figtree,Segoe UI,Helvetica,Arial,sans-serif"
SERIF = "Cormorant Garamond,Didot,Palatino Linotype,Palatino,Cambria,serif"
THEMES = {
    "dark": {"card": "#081230", "edge": "#24356b", "text": "#f3efe6", "muted": "#a4b0cc", "gold": "#e3bd72", "ruby": "#ff5c7a", "blue": "#6f95ff", "rest": "#16244f"},
    "light": {"card": "#f8f6f0", "edge": "#d3d0c4", "text": "#101b3d", "muted": "#56617f", "gold": "#94661a", "ruby": "#b3123a", "blue": "#2348b8", "rest": "#e4e1d6"},
}  # fmt: skip
MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def save(name, theme, height, label, body, style=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-label="{label}">'
        f"<style>{style}{MOTION}</style>{body}</svg>\n"
    )
    (ROOT / "assets" / f"{name}-{theme}.svg").write_text(svg, encoding="utf8", newline="\n")


def text(x, y, words, size, fill, family=SANS, anchor="start", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{words}</text>'


def card(c, width, height, x=0):
    return f'<rect x="{x + 1}" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{c["card"]}" stroke="{c["edge"]}"/>'


def capital(words):
    return words[0].upper() + words[1:]


def stats(theme, c):
    s = evidence["screen"]
    cards = [
        (f"{s['samples']:,}", f"samples in {s['datasets']} datasets", c["text"]),
        (f"{s['dataset_pairs']:,}", "pairs of datasets compared", c["gold"]),
        (str(evidence["copies"]), "arrays counted twice", c["ruby"]),
        ("1.00", "AUC of pure noise on copies", c["gold"]),
    ]
    width, body = 292.5, ""
    for i, (value, label, color) in enumerate(cards):
        x = i * (width + 10)
        body += card(c, width, 160, x) + text(x + width / 2, 86, value, 58, color, SERIF, "middle", 600)
        body += text(x + width / 2, 124, label, 18, c["muted"], anchor="middle")
    save("stats", theme, 160, ", ".join(f"{v} {label}" for v, label, _ in cards), body)


def pairs(theme, c):
    left, wide = 440, 560
    body = card(c, 1200, 462) + text(
        48, 52, "How much of the smaller dataset is also in the other one", 25, c["text"], SERIF, weight=600
    )
    body += f'<rect x="800" y="38" width="14" height="14" rx="3" fill="{c["ruby"]}"/>' + text(
        822, 51, "no note in GEO", 16, c["muted"]
    )
    body += f'<rect x="980" y="38" width="14" height="14" rx="3" fill="{c["gold"]}"/>' + text(
        1002, 51, "linked in GEO", 16, c["muted"]
    )
    for i, p in enumerate(sorted(evidence["pairs"], key=lambda p: (p["disclosed"], -p["shared"] / p["of"]))):
        y, color, share = 92 + i * 59, c["gold"] if p["disclosed"] else c["ruby"], p["shared"] / p["of"]
        body += text(48, y + 12, capital(p["name"]), 19, c["text"]) + text(
            48, y + 33, p["pair"].replace("/", " and "), 14, c["muted"]
        )
        body += f'<rect x="{left}" y="{y}" width="{wide}" height="24" rx="12" fill="{c["rest"]}"/>'
        body += f'<rect class="b" style="animation-delay:{i * 0.12:.2f}s" x="{left}" y="{y}" width="{wide * share:.1f}" height="24" rx="12" fill="{color}"/>'
        body += text(left + wide + 24, y + 18, f"{p['shared']} of {p['of']}", 19, c["text"])
    style = ".b{transform-box:fill-box;transform-origin:left;animation:g 1.4s cubic-bezier(.2,.7,.2,1) both}@keyframes g{from{transform:scaleX(0)}}"
    save("pairs", theme, 462, "Share of the smaller dataset that is also in its partner, for six pairs", body, style)


def effect(theme, c):
    order = ["myocardial infarction", "dilated cardiomyopathy", "Kawasaki disease", "pulmonary hypertension"]
    rows = sorted((e for e in evidence["effect"] if e["model"] == "svm"), key=lambda e: order.index(e["condition"]))
    span, low, body = 340, 0.4, card(c, 1200, 430)
    panels = [
        (330, "With the real diagnoses", "auc_seen", "auc_unseen"),
        (790, "With shuffled diagnoses", "random_seen", "random_unseen"),
    ]
    for x0, title, seen, unseen in panels:
        body += text(x0, 52, title, 25, c["text"], SERIF, weight=600)
        for v in (0.5, 0.75, 1.0):
            x = x0 + (v - low) / (1 - low) * span
            body += f'<path d="M{x:.1f} 78V360" stroke="{c["edge"]}"/>' + text(x, 382, f"{v:g}", 15, c["muted"], anchor="middle")
        for i, e in enumerate(rows):
            y, a, b = 112 + i * 68, *(x0 + (e[k] - low) / (1 - low) * span for k in (unseen, seen))
            body += f'<path d="M{a:.1f} {y}H{b:.1f}" stroke="{c["muted"]}" stroke-width="3" opacity=".6"/>'
            body += f'<circle cx="{a:.1f}" cy="{y}" r="9" fill="{c["card"]}" stroke="{c["blue"]}" stroke-width="4"/><circle cx="{b:.1f}" cy="{y}" r="9" fill="{c["gold"]}"/>'
    for i, e in enumerate(rows):
        body += text(48, 118 + i * 68, capital(e["condition"]), 19, c["text"]) + (
            text(48, 138, "primary analysis", 14, c["muted"]) if i == 0 else ""
        )
    body += f'<circle cx="56" cy="403" r="7" fill="{c["gold"]}"/>' + text(72, 408, "array in training", 15, c["muted"])
    body += f'<circle cx="208" cy="403" r="6" fill="{c["card"]}" stroke="{c["blue"]}" stroke-width="3"/>' + text(
        224, 408, "array not in training", 15, c["muted"]
    )
    body += text(1130, 411, "mean AUC, SVM, 500 splits", 15, c["muted"], anchor="end")
    save(
        "effect",
        theme,
        430,
        "Mean AUC for test samples whose arrays were or were not in the training data, with real and with shuffled diagnoses",
        body,
    )


for name, colors in THEMES.items():
    stats(name, colors)
    pairs(name, colors)
    effect(name, colors)
