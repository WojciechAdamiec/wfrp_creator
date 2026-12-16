from colorsys import hsv_to_rgb
from html import escape

from rich.console import Console
from rich.text import Text

from wfrp.stats import compute_value_of_stats


def talent_label(talent):
    return f"{talent.name} ({talent.description})" if talent.description else talent.name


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


def race_card(race, selected, color_values=False):
    colors = (
        "#67e8f9", "#e879f9", "#86efac", "#fb7185", "#fde047",
        "#93c5fd", "#c4b5fd", "#fbbf24", "#38bdf8", "#d6cb7e",
    )
    baselines = {
        "MOVE": 4,
        "EXTRA": 2,
        "RES": 1,
        "FATE": 1 if any(label.upper() == "EXTRA" for label in race.attributes) else 3,
        "FORT": 2,
    }

    def value_style(label, value, primary):
        baseline = 20 if primary else baselines.get(label.upper())
        if not color_values or baseline is None:
            return ""
        hue = min(max(value / baseline, 0), 2) / 6
        red, green, blue = hsv_to_rgb(hue, 1, 1)
        return f";color:#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"

    def rows(stats, primary):
        return "".join(
            f'<div style="display:grid;grid-template-columns:1fr 1fr;color:{colors[index % len(colors)]}">'
            f'<span style="text-align:right;padding:0.12rem 0.5rem 0.12rem 0;'
            f'border-right:1px solid #566273">{escape(label)}</span>'
            f'<strong style="text-align:left;padding:0.12rem 0 0.12rem 0.5rem'
            f'{value_style(label, value, primary)}">{value}</strong></div>'
            for index, (label, value) in enumerate(stats)
        )

    border = "#fb7185" if selected else "#394454"
    return (
        f'<div style="background:#19212d;border:1px solid {border};border-radius:0.8rem;'
        'padding:1.1rem 1rem;min-height:36rem;display:flex;flex-direction:column;'
        'color:#f1f5f9;font-size:1.05rem;line-height:1.4;overflow-wrap:anywhere">'
        f'<div style="font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">{escape(race.name)}</div>'
        f'{rows(race.characteristics.items(), True)}'
        '<div style="border-top:1px solid #394454;margin:0.55rem 0"></div>'
        f'{rows(race.attributes.items(), False)}'
        '<div style="border-top:1px solid #394454;margin:0.7rem 0"></div>'
        f'<div style="text-align:center"><strong>Size:</strong> {rich_html(race.size)}</div>'
        f'<div style="margin-top:0.45rem;text-align:center">'
        f'<strong>Wounds:</strong><br>{rich_html(race.wounds)}</div>'
        '</div>'
    )


def stats_card(block, index, selected, rules):
    border = "#fb7185" if selected else "#394454"

    def value_color(value):
        red, green, blue = hsv_to_rgb((value - 2) / 54, 1, 1)
        return f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"

    values = "".join(
        f'<div style="padding:0.18rem 0;color:{value_color(value)}">{value}</div>'
        for value in block
    )
    totals = ""
    if rules.show_stat_values:
        value = compute_value_of_stats(block, rules)
        totals = (
            '<div style="border-top:1px solid #394454;padding-top:0.35rem">'
            f'<div>SUM: <strong>{sum(block)}</strong></div>'
            f'<div>VALUE: <strong>{value}</strong></div></div>'
        )
    return (
        f'<div style="background:#19212d;border:1px solid {border};border-radius:0.8rem;'
        'padding:1.1rem 1rem;'
        'text-align:center;color:#f1f5f9;font-size:1.05rem;line-height:1.4">'
        f'<div style="font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">Set {index + 1}</div>'
        f'<div style="font-size:1.15rem">{values}</div>'
        f'{totals}</div>'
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
    preset = character["preset"]
    if character["stats"] is not None:
        return stats_card(character["stats"], character["stats_candidate"], False, preset.stats)
    point_buy = preset.point_buy
    return (
        '<div style="background:#19212d;border:1px solid #394454;border-radius:0.8rem;'
        'padding:1.1rem 1rem;color:#f1f5f9;text-align:center">'
        '<div style="font-size:1.25rem;font-weight:700">Point-buy</div>'
        f'<div style="font-size:1.15rem;margin-top:0.7rem">{point_buy.points} points</div>'
        f'<div style="color:#cbd5e1;margin-top:0.4rem">'
        f'{point_buy.min_per_stat}–{point_buy.max_per_stat} per stat</div></div>'
    )


def summary_sign_card(sign):
    return (
        '<div style="background:#19212d;border:1px solid #394454;border-radius:0.8rem;'
        'padding:1.1rem 1rem;color:#f1f5f9;white-space:pre-line">'
        f'<div style="color:#67e8f9;font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">'
        f'{escape(sign.NAME)}</div>{rich_html(sign.SELECTED_EFFECT)}</div>'
    )
