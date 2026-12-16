from pathlib import Path
from unittest.mock import PropertyMock, patch

from streamlit.testing.v1 import AppTest

from creator import CharacterCreation
from races import RACES_DISTRIBUTION
from random_talents import RANDOM_TALENTS
from star_sign import StarSign
from star_signs import STAR_SIGNS_DISTRIBUTION
from weighted_set import WeightedSet


APP_PATH = str(Path(__file__).resolve().parents[1] / "web" / "app.py")


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_character_flow_is_isolated_and_downloadable():
    original_talents = list(RANDOM_TALENTS)
    first = AppTest.from_file(APP_PATH).run()
    second = AppTest.from_file(APP_PATH).run()
    first.text_input[0].set_value("Luck, Luck,").run()
    first.number_input[0].set_value(2).run()
    click(first, "Start")
    click(second, "Start")

    assert len(first.session_state["character"]["detected"]) == 1
    assert len(second.session_state["character"]["available"]) == len(original_talents)

    first.selectbox[0].select("Dwarf").run()
    click(first, "Confirm race")
    blocks = first.session_state["character"]["stats_blocks"]
    assert all(CharacterCreation().is_stat_set_valid(block) for block in blocks)
    first.radio[0].set_value("Set 2").run()
    assert first.session_state["character"]["stats_blocks"] == blocks
    click(first, "Confirm stats")
    first.selectbox[0].select("The Witchling Star").run()
    click(first, "Create character")

    character = first.session_state["character"]
    assert character["race"].NAME == "Dwarf"
    assert character["stats"] == blocks[1]
    assert len(character["talents"]) == 2
    assert all(talent.name != "Luck" for pair in character["talents"] for talent in pair)
    assert "Dwarf" in character["report_html"]
    assert "The Witchling Star" in character["report_html"]
    assert "Random Talents" in character["report_html"]
    assert RANDOM_TALENTS == original_talents
    assert second.session_state["character"]["step"] == "race"

    click(first, "Create another character")
    assert first.session_state["character"]["step"] == "setup"


def test_point_buy_and_talent_limit():
    app = AppTest.from_file(APP_PATH).run()
    app.text_input[0].set_value("Luck, Flee!").run()
    app.number_input[0].set_value(len(RANDOM_TALENTS) // 2).run()
    click(app, "Start")
    assert app.error
    assert app.session_state["character"]["step"] == "setup"

    app.number_input[0].set_value(0).run()
    click(app, "Start")
    click(app, "Confirm race")
    app.radio[0].set_value("Point-buy (105 points, 4-18 per stat)").run()
    click(app, "Confirm stats")
    click(app, "Create character")
    assert "Point-buy" in app.session_state["character"]["report_html"]
    assert app.session_state["character"]["talents"] == []


def test_random_selections_use_the_weighted_distributions():
    app = AppTest.from_file(APP_PATH).run()
    click(app, "Start")
    with patch.object(WeightedSet, "random_value", new_callable=PropertyMock) as rolled:
        rolled.return_value = RACES_DISTRIBUTION.values[1]
        click(app, "Roll random race")
        assert app.selectbox[0].value == RACES_DISTRIBUTION.values[1].NAME
        click(app, "Confirm race")
        click(app, "Confirm stats")
        rolled.return_value = STAR_SIGNS_DISTRIBUTION.values[1]
        click(app, "Roll random star sign")
        assert app.selectbox[0].value == STAR_SIGNS_DISTRIBUTION.values[1].NAME


def test_new_star_sign_roll_does_not_mutate_original():
    class Effects:
        def __init__(self):
            self.count = 0

        @property
        def random_value(self):
            self.count += 1
            return f"Effect {self.count}"

    effects = Effects()
    original = StarSign("Test", "Roll", effects)
    first = original.new_roll()
    second = original.new_roll()
    assert original.SELECTED_EFFECT == "Effect 1"
    assert first.SELECTED_EFFECT == "Effect 2"
    assert second.SELECTED_EFFECT == "Effect 3"
