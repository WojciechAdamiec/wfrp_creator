import sys
from pathlib import Path
from secrets import token_urlsafe

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from web.components import (
    race_card, rich_html, stats_card, summary_sign_card, summary_stats_card,
    talent_card, talent_label,
)
from web.report import make_report
from wfrp.presets import PresetError, load_presets
from wfrp.randomness import SEED_ALGORITHM, seeded_random
from wfrp.stats import get_set_of_stats


def select_race(race):
    st.session_state.character["race_candidate"] = race


def select_stats(choice):
    st.session_state.character["stats_candidate"] = choice


def roll_race():
    select_race(st.session_state.character["preset"].races.random_value)


def select_star_sign(sign):
    st.session_state.character["sign_candidate"] = sign


def roll_star_sign():
    signs = st.session_state.character["preset"].star_signs
    if signs is None:
        raise RuntimeError("The selected preset does not have any star signs.")
    select_star_sign(signs.random_value)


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
    character["sign"] = (
        character["sign_candidate"].new_roll(seeded_random(character["seed"], "witchling"))
        if character["preset"].star_signs_enabled else None
    )
    character["report_html"] = make_report(character)
    character["step"] = "result"


def start_over():
    for key in ("character", "preset_input", "seed_input", "stats_choice", "talent_count", "sign_choice"):
        st.session_state.pop(key, None)


st.set_page_config(page_title="WFRP Character Creator", layout="wide")
st.html(
    '<style>div[data-testid="stMainBlockContainer"] {'
    'max-width: 1920px; padding: 3rem 1rem 2rem;}</style>'
)
st.title("Warhammer Fantasy Roleplay Character Creator")

if "character" not in st.session_state:
    st.session_state.character = {"step": "introduction"}
elif st.session_state.character["step"] != "introduction" and (
    "seed" not in st.session_state.character or "preset" not in st.session_state.character
):
    st.session_state.character = {"step": "introduction"}
    st.warning("The app was updated. Please start a new character to select a rules preset.")

character = st.session_state.character

if character["step"] == "introduction":
    st.subheader("Introduction")
    try:
        presets = load_presets()
    except PresetError as exc:
        st.error(f"Could not load rules presets: {exc}")
        st.stop()
    presets_by_name = {preset.name: preset for preset in presets}
    st.write("Enter the seed from your GM, or leave it blank to generate one.")
    preset_column, seed_column, _ = st.columns([1, 1, 4])
    preset_name = preset_column.selectbox("Rules preset", list(presets_by_name), key="preset_input")
    seed = seed_column.text_input(
        "Seed (optional)",
        key="seed_input",
        max_chars=128,
        help="Seeds are case-sensitive. Leading and trailing spaces are ignored.",
    )
    if st.button("Start character creation", type="primary"):
        character.update(
            seed=seed.strip() or token_urlsafe(16),
            preset=presets_by_name[preset_name],
            step="race",
        )
        st.rerun()

else:
    preset = character["preset"]
    st.text(f"Rules preset: {preset.name}  |  Seed: {character['seed']}  |  Algorithm: {SEED_ALGORITHM}")

if character["step"] == "race":
    st.subheader("Race Selection")
    st.write("Choose a race or roll a random one. Either way there is no additional experience.")
    races = preset.races.values
    widths = [1] * len(races) + [0.8]
    columns = st.columns(widths, gap="small")
    for column, race in zip(columns, races):
        column.html(race_card(race, character.get("race_candidate") is race, color_values=True))

    buttons = st.columns(widths, gap="small")
    for index, (column, race) in enumerate(zip(buttons, races)):
        column.button(
            race.name,
            key=f"race-{index}",
            on_click=select_race,
            args=(race,),
            use_container_width=True,
            type="primary" if character.get("race_candidate") is race else "secondary",
        )
    buttons[-1].button(
        "Random", key="random-race", on_click=roll_race, use_container_width=True
    )
    race = character.get("race_candidate")
    if race is not None:
        st.write(f"Selected race: {race.name}")
        if st.button("Confirm race", type="primary"):
            rng = seeded_random(character["seed"], "stats")
            try:
                blocks = [
                    sorted(get_set_of_stats(preset.stats, rng), reverse=True)
                    for _ in range(preset.stats.number_of_stats_set)
                ]
            except RuntimeError as exc:
                st.error(str(exc))
            else:
                character.update(step="stats", race=race, stats_blocks=blocks)
                st.rerun()

elif character["step"] == "stats":
    st.subheader("Stats Selection")
    st.write(f"Selected race: {character['race'].name}")
    st.write("Choose a rolled set or point-buy. The rolled values can be assigned to any stats.")
    columns = st.columns(
        [1, 0.12] + [0.65] * preset.stats.number_of_stats_set
        + [max(0.65, 5.68 - 0.65 * preset.stats.number_of_stats_set)],
        gap="small",
    )
    columns[0].html(race_card(character["race"], False))
    columns[1].html(
        '<div style="border-left:1px solid #566273;height:36rem;margin:auto;width:1px"></div>'
    )
    for index, (column, block) in enumerate(zip(columns[2:-1], character["stats_blocks"])):
        column.html(stats_card(block, index, character.get("stats_candidate") == index, preset.stats))
        column.button(
            f"Set {index + 1}",
            on_click=select_stats,
            args=(index,),
            use_container_width=True,
            type="primary" if character.get("stats_candidate") == index else "secondary",
        )
    st.button(
        f"Point-buy: {preset.point_buy.points} points "
        f"({preset.point_buy.min_per_stat}-{preset.point_buy.max_per_stat} per stat)",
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
        max_count = min(5, len(preset.talents) // 2)
        count = count_column.selectbox(
            "Number of random talents",
            range(max_count + 1),
            index=min(3, max_count),
            key="talent_count",
        )
        if st.button("Generate talents", type="primary"):
            deck = list(preset.talents)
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
            if preset.star_signs_enabled:
                character["step"] = "sign"
            else:
                create_character()
            st.rerun()
        discarded_column.markdown("**Discarded talents**")
        if character["discarded_talents"]:
            for talent in character["discarded_talents"]:
                discarded_column.write(talent_label(talent))
        else:
            discarded_column.write("None")

elif character["step"] == "sign":
    signs = preset.star_signs
    if signs is None:
        st.error("The selected preset does not have any star signs.")
        st.stop()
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

    for index, sign in enumerate(signs.values):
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
    race_column.html(race_card(character["race"], False, color_values=True))
    stats_column.subheader("Stats")
    stats_column.html(summary_stats_card(character))
    if character["sign"] is not None:
        sign_column.subheader("Star Sign")
        sign_column.html(summary_sign_card(character["sign"]))
    sign_column.metric("Starting Experience", f"{preset.starting_exp} XP")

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
                    f"{talent_label(entry['discarded'])} → "
                    f"{talent_label(entry['replacement'])}"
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
