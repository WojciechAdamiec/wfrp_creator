import sys
from pathlib import Path
from secrets import token_urlsafe

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from web.components import (
    plain, race_card, rich_html, stats_card, summary_sign_card, summary_stats_card,
    talent_card,
)
from web.report import make_report
from wfrp.data.races import RACES, RACES_DISTRIBUTION
from wfrp.data.random_talents import RANDOM_TALENTS
from wfrp.data.star_signs import STAR_SIGNS, STAR_SIGNS_DISTRIBUTION
from wfrp.randomness import SEED_ALGORITHM, seeded_random
from wfrp.stats import NUMBER_OF_STATS_SET, POINT_BUY, STARTING_EXP, get_set_of_stats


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
    replacement = character["remaining_talents"].pop(0)
    discarded = character["talents"][pair_index][option_index]
    character["discarded_talents"].append(discarded)
    character["reroll_history"].append({
        "pair": pair_index + 1,
        "option": "AB"[option_index],
        "discarded": discarded,
        "replacement": replacement,
    })
    character["talents"][pair_index][option_index] = replacement


def create_character():
    character = st.session_state.character
    character["sign"] = character["sign_candidate"].new_roll(
        seeded_random(character["seed"], "witchling")
    )
    character["report_html"] = make_report(character)
    character["step"] = "result"


def start_over():
    for key in ("character", "seed_input", "stats_choice", "talent_count", "sign_choice"):
        st.session_state.pop(key, None)


st.set_page_config(page_title="WFRP Character Creator", layout="wide")
st.html(
    '<style>div[data-testid="stMainBlockContainer"] {'
    'max-width: 1920px; padding: 3rem 1rem 2rem;}</style>'
)
st.title("Warhammer Fantasy Roleplay Character Creator")

if "character" not in st.session_state:
    st.session_state.character = {"step": "introduction"}
elif "seed" not in st.session_state.character and st.session_state.character["step"] != "introduction":
    st.session_state.character = {"step": "introduction"}
    st.warning("The app was updated. Please start a new character to use a seed.")

character = st.session_state.character

if character["step"] == "introduction":
    st.subheader("Introduction")
    st.write("Enter the seed from your GM, or leave it blank to generate one.")
    seed = st.text_input(
        "Seed (optional)",
        key="seed_input",
        max_chars=128,
        help="Seeds are case-sensitive. Leading and trailing spaces are ignored.",
    )
    if st.button("Start character creation", type="primary"):
        character.update(seed=seed.strip() or token_urlsafe(16), step="race")
        st.rerun()

else:
    st.text(f"Seed: {character['seed']}  |  Algorithm: {SEED_ALGORITHM}")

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
            rng = seeded_random(character["seed"], "stats")
            character.update(
                step="stats",
                race=race,
                stats_blocks=[
                    sorted(get_set_of_stats(rng), reverse=True)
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
            deck = list(RANDOM_TALENTS)
            seeded_random(character["seed"], "talents").shuffle(deck)
            chosen = deck[:count * 2]
            character.update(
                talents=[list(pair) for pair in zip(chosen[::2], chosen[1::2])],
                remaining_talents=deck[count * 2:],
                discarded_talents=[],
                reroll_history=[],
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
        if character["reroll_history"]:
            for entry in character["reroll_history"]:
                st.write(
                    f"Talent {entry['pair']}, option {entry['option']}: "
                    f"{plain(entry['discarded'].full_name)} → "
                    f"{plain(entry['replacement'].full_name)}"
                )
        else:
            st.write("None")

    st.download_button(
        "Download character as HTML",
        character["report_html"],
        file_name="character.html",
        mime="text/html",
    )
    st.button("Create another character", on_click=start_over)
