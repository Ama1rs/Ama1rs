from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree


SVG_NAMESPACE = "http://www.w3.org/2000/svg"
NS = {"svg": SVG_NAMESPACE}
ElementTree.register_namespace("", SVG_NAMESPACE)

COMMON = {
    "user": "Ama1rs",
    "card_width": 340,
    "card_height": 272,
    "disable_animations": "true",
    "hide_total_contributions": "true",
    "border": "5687A8",
    "stroke": "5687A8",
}
THEMES = {
    "dark": {"background": "0D1117", "accent": "D6A56C", "text": "E6DCC8", "label": "79A88B", "dates": "E6DCC8"},
    "light": {"background": "E6DCC8", "accent": "8D552B", "text": "0D1117", "label": "315C45", "dates": "304F60"},
}


def render_card(theme):
    query = urlencode({
        **COMMON,
        "background": theme["background"],
        "ring": theme["accent"],
        "fire": theme["accent"],
        "currStreakNum": theme["text"],
        "sideNums": theme["text"],
        "currStreakLabel": theme["label"],
        "sideLabels": theme["label"],
        "dates": theme["dates"],
    })
    request = Request(
        f"https://streak-stats.demolab.com/?{query}",
        headers={"User-Agent": "Ama1rs GitHub profile SVG refresh"},
    )
    with urlopen(request, timeout=20) as response:
        svg = ElementTree.fromstring(response.read(100_000))

    mask = svg.find(".//svg:mask[@id='mask_out_ring_behind_fire']/svg:ellipse", NS)
    ring = svg.find(".//svg:g[@mask='url(#mask_out_ring_behind_fire)']/svg:circle", NS)
    if mask is None or ring is None or svg.get("viewBox") != "0 0 340 272":
        raise ValueError("Unexpected SVG layout from Streak Stats")

    # The provider moves the ring for a custom card height but leaves the cutout at its default height.
    top_of_ring = float(ring.attrib["cy"]) - float(ring.attrib["r"])
    mask.set("cy", f"{top_of_ring:g}")
    ElementTree.indent(svg, space="  ")
    return ElementTree.tostring(svg, encoding="unicode") + "\n"


if __name__ == "__main__":
    cards = {name: render_card(theme) for name, theme in THEMES.items()}
    for name, card in cards.items():
        Path(f"assets/streak-{name}.svg").write_text(card, encoding="utf-8")
