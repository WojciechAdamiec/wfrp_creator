import sys
from io import StringIO
from pathlib import Path
from random import sample

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from rich.console import Console
from rich.table import Table
from rich.text import Text

from creator import CharacterCreation, NUMBER_OF_STATS_SET, POINT_BUY, STARTING_EXP
from races import RACES, RACES_DISTRIBUTION
from random_talents import RANDOM_TALENTS
from star_signs import STAR_SIGNS, STAR_SIGNS_DISTRIBUTION


def plain(text):
    return Text.from_markup(text).plain


def roll_race():
    st.session_state.race_choice = RACES_DISTRIBUTION.random_value.NAME


def roll_star_sign():
    st.session_state.sign_choice = STAR_SIGNS_DISTRIBUTION.random_value.NAME


def render_table(table):
    output = StringIO()
    Console(file=output, width=80).print(table)
    return output.getvalue()


def make_report(character):
    output = StringIO()
    console = Console(file=output, record=True, width=100)
    console.print("Character Creation", style="bold red")
    console.print(character["race"].get_table_with_race())

    stats = Table(title="Stats")
    stats.add_column("VALUE", justify="center")
    if character["stats"] is None:
        stats.add_row(f"Point-buy: {POINT_BUY} points (4-18 per stat)")
    else:
        for value in character["stats"]:
            stats.add_row(str(value))
        stats.add_row(f"SUM: {sum(character['stats'])}")
        stats.add_row(f"VALUE: {CharacterCreation().compute_value_of_stats(character['stats'])}")
    console.print(stats)
    console.print(character["sign"].get_table_with_star_sign())

    detected = Table(title="Detected talents from random pool")
    detected.add_column("Talent")
    for talent in character["detected"]:
        detected.add_row(talent.full_name)
    console.print(detected)

    talents = Table(title="Random Talents")
    talents.add_column("#")
    talents.add_column("Talent A")
    talents.add_column("Talent B")
    for index, (first, second) in enumerate(character["talents"], 1):
        talents.add_row(str(index), first.full_name, second.full_name)
    console.print(talents)
    console.print(
        "- You can either choose a career or pick a random one. "
        "Either way there no additional experience."
    )
    console.print(f"- Starting experience is {STARTING_EXP}.")
    return console.export_text(clear=False), console.export_html()


def start_over():
    for key in ("character", "race_choice", "stats_choice", "sign_choice"):
        st.session_state.pop(key, None)


st.set_page_config(page_title="WFRP Character Creator", layout="wide")
st.title("Warhammer Fantasy Roleplay Character Creator")

if "character" not in st.session_state:
    st.session_state.character = {"step": "setup"}

character = st.session_state.character

if character["step"] == "setup":
    st.subheader("Setup")
    used = st.text_input("Already used talents", help="Separate talent names with commas.")
    count = st.number_input(
        "Number of random talents",
        min_value=0,
        max_value=len(RANDOM_TALENTS) // 2,
        value=3,
        step=1,
    )
    if st.button("Start", type="primary"):
        names = [name.strip() for name in used.split(",") if name.strip()]
        detected = (
            list(dict.fromkeys(CharacterCreation().detect_talents(",".join(names))))
            if names else []
        )
        available = [talent for talent in RANDOM_TALENTS if talent not in detected]
        if count * 2 > len(available):
            st.error(f"Not enough talents remain. Choose at most {len(available) // 2}.")
        else:
            character.update(step="race", detected=detected, available=available, count=count)
            st.rerun()

elif character["step"] == "race":
    st.subheader("Choose a race")
    st.write("Choose a race or roll a random one. Either way there is no additional experience.")
    race_name = st.selectbox("Race", [race.NAME for race in RACES], key="race_choice")
    st.button("Roll random race", on_click=roll_race)
    race = next(race for race in RACES if race.NAME == race_name)
    st.code(render_table(race.get_table_with_race()), language=None)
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
    st.subheader("Choose stats")
    generator = CharacterCreation()
    columns = {}
    for index, block in enumerate(character["stats_blocks"], 1):
        columns[f"Set {index}"] = [
            *map(str, block),
            f"SUM: {sum(block)}",
            f"VALUE: {generator.compute_value_of_stats(block)}",
        ]
    st.table(columns)
    options = [f"Set {index}" for index in range(1, NUMBER_OF_STATS_SET + 1)]
    options.append(f"Point-buy ({POINT_BUY} points, 4-18 per stat)")
    selected = st.radio("Stats", options, key="stats_choice")
    if st.button("Confirm stats", type="primary"):
        index = options.index(selected)
        character.update(
            step="sign",
            stats=None if index == NUMBER_OF_STATS_SET else character["stats_blocks"][index],
        )
        st.rerun()

elif character["step"] == "sign":
    st.subheader("Choose a star sign")
    st.write("Choose a star sign or roll a random one. Either way there is no additional experience.")
    sign_name = st.selectbox("Star sign", [sign.NAME for sign in STAR_SIGNS], key="sign_choice")
    st.button("Roll random star sign", on_click=roll_star_sign)
    sign = next(sign for sign in STAR_SIGNS if sign.NAME == sign_name)
    st.write(plain(sign.EFFECT))
    if st.button("Create character", type="primary"):
        chosen = sample(character["available"], character["count"] * 2)
        character.update(
            step="result",
            sign=sign.new_roll(),
            talents=list(zip(chosen[::2], chosen[1::2])),
        )
        character["report_text"], character["report_html"] = make_report(character)
        st.rerun()

elif character["step"] == "result":
    st.subheader("Your character")
    st.code(character["report_text"], language=None)
    st.download_button(
        "Download character as HTML",
        character["report_html"],
        file_name="character.html",
        mime="text/html",
    )
    st.button("Create another character", on_click=start_over)
