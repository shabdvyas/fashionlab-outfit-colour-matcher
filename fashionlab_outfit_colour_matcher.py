"""Outfit Colour Matcher — score colour harmony between garment colours.

Uses HSL hue geometry: complementary (180 deg), analogous (<=40 deg),
triadic (120 deg), split-complementary (150/210 deg) and monochrome.
Neutrals (low saturation) pair with everything.
"""
import colorsys
from dataclasses import dataclass


@dataclass
class Colour:
    name: str
    hue: float        # 0-360
    saturation: float  # 0-1
    lightness: float   # 0-1

    @property
    def is_neutral(self) -> bool:
        return self.saturation < 0.15 or self.lightness > 0.92 or self.lightness < 0.08

    def hex(self) -> str:
        r, g, b = colorsys.hls_to_rgb(self.hue / 360, self.lightness, self.saturation)
        return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def hue_gap(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def pair_score(a: Colour, b: Colour) -> tuple[float, str]:
    if a.is_neutral or b.is_neutral:
        return 92.0, "neutral anchor"
    gap = hue_gap(a.hue, b.hue)
    schemes = [(0, "monochrome"), (30, "analogous"), (120, "triadic"),
               (150, "split-complementary"), (180, "complementary")]
    best_gap, label = min(schemes, key=lambda s: abs(gap - s[0]))
    score = max(20.0, 100.0 - abs(gap - best_gap) * 1.6)
    # Penalise clashing saturation levels.
    score -= abs(a.saturation - b.saturation) * 12
    return round(score, 1), label


def outfit_report(items: list[tuple[str, Colour]]) -> dict:
    pairs = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            score, scheme = pair_score(items[i][1], items[j][1])
            pairs.append((items[i][0], items[j][0], score, scheme))
    overall = round(sum(p[2] for p in pairs) / len(pairs), 1) if pairs else 0.0
    verdict = ("Excellent harmony" if overall >= 85 else
               "Good harmony" if overall >= 70 else
               "Risky combination" if overall >= 50 else "Colour clash")
    return {"pairs": pairs, "overall": overall, "verdict": verdict}


def suggest_accent(base: Colour) -> list[Colour]:
    return [Colour("complementary accent", (base.hue + 180) % 360, 0.65, 0.5),
            Colour("analogous accent", (base.hue + 30) % 360, 0.6, 0.55),
            Colour("triadic accent", (base.hue + 120) % 360, 0.6, 0.5)]


if __name__ == "__main__":
    outfit = [
        ("Navy blazer", Colour("navy", 222, 0.55, 0.28)),
        ("White shirt", Colour("white", 0, 0.0, 0.97)),
        ("Tan chinos", Colour("tan", 32, 0.45, 0.62)),
        ("Burgundy loafers", Colour("burgundy", 345, 0.55, 0.30)),
    ]
    print("=== Outfit Colour Matcher ===")
    for garment, c in outfit:
        print(f"{garment:18s} {c.name:10s} {c.hex()}  hue={c.hue:.0f}")
    report = outfit_report(outfit)
    print("\nPairwise harmony:")
    for a, b, score, scheme in report["pairs"]:
        print(f"  {a} + {b}: {score}/100 ({scheme})")
    print(f"\nOverall score: {report['overall']}/100 — {report['verdict']}")
    print("\nSuggested accents for the blazer:")
    for accent in suggest_accent(outfit[0][1]):
        print(f"  {accent.name}: {accent.hex()} (hue {accent.hue:.0f})")
