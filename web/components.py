from colorsys import hsv_to_rgb
from html import escape

from rich.console import Console
from rich.text import Text

from wfrp.stats import POINT_BUY, compute_value_of_stats


def plain(text):
    return Text.from_markup(text).plain


def rich_html(text):
    console = Console()
    colors = {
        "red": "#fb7185",
        "green": "#86efac",
        "cyan": "#67e8f9",
        "deep_sky_blue1": "#38bdf8",
    }
    parts = []
    for segment in Text.from_markup(text).render(console):
        content = escape(segment.text)
        if segment.style:
            css = segment.style.get_html_style()
            if segment.style.color and segment.style.color.name in colors:
                css += f"; color: {colors[segment.style.color.name]}"
            content = f'<span style="{escape(css, quote=True)}">{content}</span>'
        parts.append(content)
    return "".join(parts)


def race_card(race, selected):
    colors = (
        "#67e8f9", "#e879f9", "#86efac", "#fb7185", "#fde047",
        "#93c5fd", "#c4b5fd", "#fbbf24", "#38bdf8", "#d6cb7e",
    )
    primary_stats = (
        ("WS", race.WS), ("BS", race.BS), ("S", race.S), ("T", race.T),
        ("I", race.I), ("AG", race.AG), ("DEX", race.DEX), ("INT", race.INT),
        ("WP", race.WP), ("FEL", race.FEL),
    )
    secondary_stats = (
        ("FATE", race.FATE), ("RES", race.RESILIENCE),
        ("EXTRA", race.EXTRA_POINTS), ("MOVE", race.MOVEMENT),
    )

    def rows(stats):
        return "".join(
            f'<div style="display:grid;grid-template-columns:1fr 1fr;color:{colors[index]}">'
            f'<span style="text-align:right;padding:0.12rem 0.5rem 0.12rem 0;'
            f'border-right:1px solid #566273">{label}</span>'
            f'<strong style="text-align:left;padding:0.12rem 0 0.12rem 0.5rem">{value}</strong></div>'
            for index, (label, value) in enumerate(stats)
        )

    border = "#fb7185" if selected else "#394454"
    return (
        f'<div style="background:#19212d;border:1px solid {border};border-radius:0.8rem;'
        'padding:1.1rem 1rem;min-height:36rem;display:flex;flex-direction:column;'
        'color:#f1f5f9;font-size:1.05rem;line-height:1.4;overflow-wrap:anywhere">'
        f'<div style="font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">{escape(race.NAME)}</div>'
        f'{rows(primary_stats)}'
        '<div style="border-top:1px solid #394454;margin:0.55rem 0"></div>'
        f'{rows(secondary_stats)}'
        '<div style="border-top:1px solid #394454;margin:0.7rem 0"></div>'
        f'<div style="text-align:center"><strong>Size:</strong> {rich_html(race.SIZE)}</div>'
        f'<div style="margin-top:0.45rem;text-align:center">'
        f'<strong>Wounds:</strong><br>{rich_html(race.WOUNDS)}</div>'
        '</div>'
    )


def stats_card(block, index, selected):
    border = "#fb7185" if selected else "#394454"

    def value_color(value):
        red, green, blue = hsv_to_rgb((value - 2) / 54, 1, 1)
        return f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"

    values = "".join(
        f'<div style="padding:0.18rem 0;color:{value_color(value)}">{value}</div>'
        for value in block
    )
    value = compute_value_of_stats(block)
    return (
        f'<div style="background:#19212d;border:1px solid {border};border-radius:0.8rem;'
        'padding:1.1rem 1rem;'
        'text-align:center;color:#f1f5f9;font-size:1.05rem;line-height:1.4">'
        f'<div style="font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">Set {index + 1}</div>'
        f'<div style="font-size:1.15rem">{values}</div>'
        '<div style="border-top:1px solid #394454;padding-top:0.35rem">'
        f'<div>SUM: <strong>{sum(block)}</strong></div>'
        f'<div>VALUE: <strong>{value}</strong></div></div></div>'
    )


def talent_card(talent):
    return (
        '<div style="box-sizing:border-box;width:100%;height:5.5rem;overflow:auto;'
        'background:#19212d;border:1px solid #394454;border-radius:0.8rem;'
        'padding:0.7rem 1rem;color:#f1f5f9">'
        f'<div style="font-weight:700">{escape(talent.name)}</div>'
        f'<div style="color:#cbd5e1;font-size:0.9rem">{escape(talent.description)}</div>'
        '</div>'
    )


def summary_stats_card(character):
    if character["stats"] is not None:
        return stats_card(character["stats"], character["stats_candidate"], False)
    return (
        '<div style="background:#19212d;border:1px solid #394454;border-radius:0.8rem;'
        'padding:1.1rem 1rem;color:#f1f5f9;text-align:center">'
        '<div style="font-size:1.25rem;font-weight:700">Point-buy</div>'
        f'<div style="font-size:1.15rem;margin-top:0.7rem">{POINT_BUY} points</div>'
        '<div style="color:#cbd5e1;margin-top:0.4rem">4–18 per stat</div></div>'
    )


def summary_sign_card(sign):
    return (
        '<div style="background:#19212d;border:1px solid #394454;border-radius:0.8rem;'
        'padding:1.1rem 1rem;color:#f1f5f9;white-space:pre-line">'
        f'<div style="color:#67e8f9;font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">'
        f'{escape(sign.NAME)}</div>{rich_html(sign.SELECTED_EFFECT)}</div>'
    )
