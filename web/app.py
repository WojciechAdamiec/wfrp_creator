import sys
from html import escape
from pathlib import Path
from random import sample

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from rich.console import Console
from rich.text import Text

from creator import CharacterCreation, NUMBER_OF_STATS_SET, POINT_BUY, STARTING_EXP
from races import RACES, RACES_DISTRIBUTION
from random_talents import RANDOM_TALENTS
from star_signs import STAR_SIGNS, STAR_SIGNS_DISTRIBUTION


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


def select_race(race):
    st.session_state.character["race_candidate"] = race


def select_stats(choice):
    st.session_state.character["stats_candidate"] = choice


def roll_race():
    select_race(RACES_DISTRIBUTION.random_value)


def select_star_sign(sign):
    st.session_state.character["sign_candidate"] = sign


def roll_star_sign():
    select_star_sign(STAR_SIGNS_DISTRIBUTION.random_value)


def reroll_talent(pair_index, option_index):
    character = st.session_state.character
    replacement = sample(character["remaining_talents"], 1)[0]
    character["remaining_talents"].remove(replacement)
    character["discarded_talents"].append(character["talents"][pair_index][option_index])
    character["talents"][pair_index][option_index] = replacement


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
    colors = ("#67e8f9", "#e879f9", "#86efac")
    border = "#fb7185" if selected else "#394454"
    values = "".join(
        f'<div style="padding:0.18rem 0">{value}</div>'
        for value in block
    )
    value = CharacterCreation().compute_value_of_stats(block)
    return (
        f'<div style="background:#19212d;border:1px solid {border};border-radius:0.8rem;'
        'padding:1.1rem 1rem;'
        'text-align:center;color:#f1f5f9;font-size:1.05rem;line-height:1.4">'
        f'<div style="font-size:1.25rem;font-weight:700;margin-bottom:0.7rem">Set {index + 1}</div>'
        f'<div style="color:{colors[index]};font-size:1.15rem">{values}</div>'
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


def make_report(character):
    pairs = "".join(
        f'<h3>Talent {index} — choose one option</h3>'
        f'<div class="talent-pair">{talent_card(first)}{talent_card(second)}</div>'
        for index, (first, second) in enumerate(character["talents"], 1)
    ) or "<p>No random talents requested.</p>"
    discarded = "".join(
        f"<li>{escape(plain(talent.full_name))}</li>"
        for talent in character["discarded_talents"]
    )
    discarded = f"<ul>{discarded}</ul>" if discarded else "<p>None</p>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Character Summary</title>
<style>
body {{ background: #0e1117; color: #f1f5f9; font-family: sans-serif; margin: 0; padding: 1.5rem; }}
main {{ max-width: 1920px; margin: auto; }}
.overview {{ display: grid; grid-template-columns: minmax(180px, 260px) minmax(130px, 180px) minmax(220px, 1fr); gap: 1rem; align-items: start; }}
.talent-pair {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }}
@media (max-width: 700px) {{ .overview, .talent-pair {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body><main>
<h1>Character Summary</h1>
<div class="overview">
<section><h2>Race</h2>{race_card(character["race"], False)}</section>
<section><h2>Stats</h2>{summary_stats_card(character)}</section>
<section><h2>Star Sign</h2>{summary_sign_card(character["sign"])}
<h2>Starting Experience</h2><p>{STARTING_EXP} XP</p></section>
</div>
<section><h2>Random Talents</h2>{pairs}</section>
<section><h2>Discarded Talents</h2>{discarded}</section>
</main></body></html>"""


def create_character():
    character = st.session_state.character
    character["sign"] = character["sign_candidate"].new_roll()
    character["report_html"] = make_report(character)
    character["step"] = "result"


def start_over():
    for key in ("character", "stats_choice", "talent_count", "sign_choice"):
        st.session_state.pop(key, None)


st.set_page_config(page_title="WFRP Character Creator", layout="wide")
st.html(
    '<style>div[data-testid="stMainBlockContainer"] {'
    'max-width: 1920px; padding: 3rem 1rem 2rem;}</style>'
)
st.title("Warhammer Fantasy Roleplay Character Creator")

if "character" not in st.session_state:
    st.session_state.character = {"step": "race"}

character = st.session_state.character

if character["step"] == "race":
    st.subheader("Race Selection")
    st.write("Choose a race or roll a random one. Either way there is no additional experience.")
    widths = [1] * len(RACES) + [0.8]
    columns = st.columns(widths, gap="small")
    for column, race in zip(columns, RACES):
        column.html(race_card(race, character.get("race_candidate") is race))

    buttons = st.columns(widths, gap="small")
    for column, race in zip(buttons, RACES):
        column.button(
            race.NAME,
            on_click=select_race,
            args=(race,),
            use_container_width=True,
            type="primary" if character.get("race_candidate") is race else "secondary",
        )
    buttons[-1].button("Random", on_click=roll_race, use_container_width=True)
    race = character.get("race_candidate")
    if race is not None:
        st.write(f"Selected race: {race.NAME}")
        if st.button("Confirm race", type="primary"):
            generator = CharacterCreation()
            character.update(
                step="stats",
                race=race,
                stats_blocks=[
                    sorted(generator.get_set_of_stats(), reverse=True)
                    for _ in range(NUMBER_OF_STATS_SET)
                ],
            )
            st.rerun()

elif character["step"] == "stats":
    st.subheader("Stats Selection")
    st.write(f"Selected race: {character['race'].NAME}")
    st.write("Choose a rolled set or point-buy. The rolled values can be assigned to any stats.")
    columns = st.columns([1, 0.12] + [0.65] * NUMBER_OF_STATS_SET + [3.73], gap="small")
    columns[0].html(race_card(character["race"], False))
    columns[1].html(
        '<div style="border-left:1px solid #566273;height:36rem;margin:auto;width:1px"></div>'
    )
    for index, (column, block) in enumerate(zip(columns[2:-1], character["stats_blocks"])):
        column.html(stats_card(block, index, character.get("stats_candidate") == index))
        column.button(
            f"Set {index + 1}",
            on_click=select_stats,
            args=(index,),
            use_container_width=True,
            type="primary" if character.get("stats_candidate") == index else "secondary",
        )
    st.button(
        f"Point-buy: {POINT_BUY} points (4-18 per stat)",
        on_click=select_stats,
        args=("point_buy",),
        type="primary" if character.get("stats_candidate") == "point_buy" else "secondary",
    )
    if "stats_candidate" in character:
        choice = character["stats_candidate"]
        st.write("Selected: Point-buy" if choice == "point_buy" else f"Selected: Set {choice + 1}")
        if st.button("Confirm stats", type="primary"):
            character.update(
                step="talents",
                stats=None if choice == "point_buy" else character["stats_blocks"][choice],
            )
            st.rerun()

elif character["step"] == "talents":
    st.subheader("Talents Selection")
    st.write("Generate two choices for each random talent. Reroll any talents you already have.")
    if "talents" not in character:
        count_column, _ = st.columns([1, 5])
        count = count_column.selectbox(
            "Number of random talents",
            range(6),
            index=3,
            key="talent_count",
        )
        if st.button("Generate talents", type="primary"):
            chosen = sample(RANDOM_TALENTS, count * 2)
            character.update(
                talents=[list(pair) for pair in zip(chosen[::2], chosen[1::2])],
                remaining_talents=[talent for talent in RANDOM_TALENTS if talent not in chosen],
                discarded_talents=[],
            )
            st.rerun()
    else:
        if not character["talents"]:
            st.info("No random talents requested.")
        if character["talents"] and not character["remaining_talents"]:
            st.warning("No unused talents remain for rerolls.")
        for pair_index, pair in enumerate(character["talents"]):
            st.markdown(f"**Talent {pair_index + 1}** — choose one option")
            columns = st.columns([1, 4, 1, 4, 2], gap="small")
            for option_index, talent in enumerate(pair):
                columns[option_index * 2].button(
                    "Reroll",
                    key=f"reroll-{pair_index}-{option_index}",
                    on_click=reroll_talent,
                    args=(pair_index, option_index),
                    disabled=not character["remaining_talents"],
                    use_container_width=True,
                )
                columns[option_index * 2 + 1].html(talent_card(talent))

        proceed_column, discarded_column = st.columns([1, 5], gap="small")
        if proceed_column.button("Confirm talents", type="primary"):
            character["step"] = "sign"
            st.rerun()
        discarded_column.markdown("**Discarded talents**")
        if character["discarded_talents"]:
            for talent in character["discarded_talents"]:
                discarded_column.write(plain(talent.full_name))
        else:
            discarded_column.write("None")

elif character["step"] == "sign":
    st.subheader("Star Sign Selection")
    st.write("Choose a star sign or roll a random one. Either way there is no additional experience.")
    st.button("Roll random star sign", on_click=roll_star_sign)
    selected_sign = character.get("sign_candidate")
    if selected_sign is not None:
        st.write(f"Selected star sign: {selected_sign.NAME}")
        st.button(
            "Confirm star sign",
            key="create-character-top",
            type="primary",
            on_click=create_character,
        )

    for index, sign in enumerate(STAR_SIGNS):
        name_column, effect_column = st.columns([1.5, 6], gap="small")
        selected = selected_sign is sign
        name_column.button(
            sign.NAME,
            key=f"star-sign-{index}",
            on_click=select_star_sign,
            args=(sign,),
            use_container_width=True,
            type="primary" if selected else "secondary",
        )
        border = "#fb7185" if selected else "#394454"
        effect_column.html(
            f'<div style="background:#19212d;border:1px solid {border};border-radius:0.6rem;'
            'padding:0.55rem 0.9rem;color:#f1f5f9;white-space:pre-line;'
            f'min-height:2.5rem">{rich_html(sign.EFFECT)}</div>'
        )

    if selected_sign is not None:
        st.button(
            "Confirm star sign",
            key="create-character-bottom",
            type="primary",
            on_click=create_character,
        )

elif character["step"] == "result":
    st.subheader("Summary")
    race_column, stats_column, sign_column, talents_column = st.columns(
        [1, 0.65, 1.8, 3.35], gap="small"
    )
    race_column.subheader("Race")
    race_column.html(race_card(character["race"], False))
    stats_column.subheader("Stats")
    stats_column.html(summary_stats_card(character))
    sign_column.subheader("Star Sign")
    sign_column.html(summary_sign_card(character["sign"]))
    sign_column.metric("Starting Experience", f"{STARTING_EXP} XP")

    with talents_column:
        st.subheader("Random Talents")
        if not character["talents"]:
            st.write("No random talents requested.")
        for index, pair in enumerate(character["talents"], 1):
            st.caption(f"Talent {index} — choose one option")
            pair_columns = st.columns(2, gap="small")
            for column, talent in zip(pair_columns, pair):
                column.html(talent_card(talent))
        st.subheader("Discarded Talents")
        if character["discarded_talents"]:
            for talent in character["discarded_talents"]:
                st.write(plain(talent.full_name))
        else:
            st.write("None")

    st.download_button(
        "Download character as HTML",
        character["report_html"],
        file_name="character.html",
        mime="text/html",
    )
    st.button("Create another character", on_click=start_over)
