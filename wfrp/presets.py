import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from rich.errors import MarkupError
from rich.text import Text

from wfrp.models.star_sign import StarSign
from wfrp.models.talent import Talent
from wfrp.stats import StatsRules
from wfrp.weighted_set import SetValue, WeightedSet


PRESETS_DIR = Path(__file__).resolve().parent.parent / "presets"


class PresetError(ValueError):
    pass


@dataclass(frozen=True)
class PresetRace:
    name: str
    characteristics: dict[str, int]
    attributes: dict[str, int]
    size: str
    wounds: str


@dataclass(frozen=True)
class PointBuy:
    points: int
    min_per_stat: int
    max_per_stat: int


@dataclass(frozen=True)
class RulesPreset:
    name: str
    fingerprint: str
    races: WeightedSet
    point_buy: PointBuy
    stats: StatsRules
    talents: tuple[Talent, ...]
    star_signs_enabled: bool
    star_signs: WeightedSet | None
    starting_exp: int


def _object(value, location):
    if not isinstance(value, dict):
        raise PresetError(f"{location} must be an object")
    return value


def _array(value, location):
    if not isinstance(value, list):
        raise PresetError(f"{location} must be an array")
    return value


def _field(data, key, location):
    if key not in data:
        raise PresetError(f"{location}.{key} is required")
    return data[key]


def _check_fields(data, allowed, location):
    unknown = data.keys() - allowed
    if unknown:
        raise PresetError(f"{location} has unknown fields: {', '.join(sorted(unknown))}")


def _string(value, location, allow_empty=False):
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise PresetError(f"{location} must be a non-empty string")
    return value


def _integer(value, location, minimum=0, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        limit = f" between {minimum} and {maximum}" if maximum is not None else f" at least {minimum}"
        raise PresetError(f"{location} must be an integer{limit}")
    return value


def _boolean(value, location):
    if not isinstance(value, bool):
        raise PresetError(f"{location} must be a boolean")
    return value


def _markup(value, location):
    text = _string(value, location)
    try:
        Text.from_markup(text)
    except MarkupError as exc:
        raise PresetError(f"{location} has invalid markup: {exc}") from exc
    return text


def _stat_map(value, location):
    data = _object(value, location)
    if not data:
        raise PresetError(f"{location} must not be empty")
    return {
        _string(key, f"{location} label"): _integer(number, f"{location}.{key}")
        for key, number in data.items()
    }


def _unique_name(name, seen, location):
    normalized = name.casefold()
    if normalized in seen:
        raise PresetError(f"{location} has duplicate name {name!r}")
    seen.add(normalized)


def _load_races(value):
    items = _array(value, "races")
    if not items:
        raise PresetError("races must contain at least one race")
    races = []
    seen = set()
    for index, value in enumerate(items):
        location = f"races[{index}]"
        data = _object(value, location)
        _check_fields(data, {"name", "weight", "characteristics", "attributes", "size", "wounds"}, location)
        name = _string(_field(data, "name", location), f"{location}.name")
        _unique_name(name, seen, "races")
        race = PresetRace(
            name=name,
            characteristics=_stat_map(_field(data, "characteristics", location), f"{location}.characteristics"),
            attributes=_stat_map(_field(data, "attributes", location), f"{location}.attributes"),
            size=_markup(_field(data, "size", location), f"{location}.size"),
            wounds=_markup(_field(data, "wounds", location), f"{location}.wounds"),
        )
        weight = _integer(_field(data, "weight", location), f"{location}.weight", 1)
        races.append(SetValue(race, weight))
    return WeightedSet(races)


def _load_stats(value):
    data = _object(value, "stats")
    _check_fields(data, {
        "number_of_stats", "number_of_stats_set", "min_value_of_stats_set",
        "min_value_of_stats_set_without_high_rolls", "max_value_of_stats_set",
        "additional_cost_for_stats", "guaranteed_high_rolls", "show_stat_values",
    }, "stats")

    def integer(key, minimum=0, maximum=None):
        return _integer(_field(data, key, "stats"), f"stats.{key}", minimum, maximum)

    raw_costs = _object(_field(data, "additional_cost_for_stats", "stats"), "stats.additional_cost_for_stats")
    costs = {}
    for key, value in raw_costs.items():
        if not isinstance(key, str) or not key.isascii() or not key.isdecimal() or str(int(key)) != key:
            raise PresetError(f"stats.additional_cost_for_stats key {key!r} must be a roll from 2 to 20")
        roll = _integer(int(key), "stats.additional_cost_for_stats roll", 2, 20)
        costs[roll] = _integer(value, f"stats.additional_cost_for_stats.{key}")

    high_rolls = tuple(
        _integer(value, "stats.guaranteed_high_rolls entry", 2, 20)
        for value in _array(_field(data, "guaranteed_high_rolls", "stats"), "stats.guaranteed_high_rolls")
    )
    rules = StatsRules(
        number_of_stats=integer("number_of_stats", 1, 100),
        number_of_stats_set=integer("number_of_stats_set", 1, 20),
        min_value_of_stats_set=integer("min_value_of_stats_set"),
        min_value_of_stats_set_without_high_rolls=integer("min_value_of_stats_set_without_high_rolls"),
        max_value_of_stats_set=integer("max_value_of_stats_set"),
        additional_cost_for_stats=costs,
        guaranteed_high_rolls=high_rolls,
        show_stat_values=_boolean(_field(data, "show_stat_values", "stats"), "stats.show_stat_values"),
    )
    if max(rules.min_value_of_stats_set, rules.min_value_of_stats_set_without_high_rolls) > rules.max_value_of_stats_set:
        raise PresetError("stats minimum values must not exceed the maximum")
    return rules


def _load_point_buy(value):
    data = _object(value, "point_buy")
    _check_fields(data, {"points", "min_per_stat", "max_per_stat"}, "point_buy")
    point_buy = PointBuy(
        points=_integer(_field(data, "points", "point_buy"), "point_buy.points"),
        min_per_stat=_integer(_field(data, "min_per_stat", "point_buy"), "point_buy.min_per_stat"),
        max_per_stat=_integer(_field(data, "max_per_stat", "point_buy"), "point_buy.max_per_stat"),
    )
    if point_buy.min_per_stat > point_buy.max_per_stat:
        raise PresetError("point_buy.min_per_stat must not exceed max_per_stat")
    return point_buy


def _load_talents(value):
    talents = []
    seen = set()
    for index, value in enumerate(_array(value, "talents")):
        location = f"talents[{index}]"
        data = _object(value, location)
        _check_fields(data, {"name", "description"}, location)
        name = _string(_field(data, "name", location), f"{location}.name")
        _unique_name(name, seen, "talents")
        description = _string(_field(data, "description", location), f"{location}.description", allow_empty=True)
        talents.append(Talent(name, description))
    return tuple(talents)


def _load_star_signs(value):
    data = _object(value, "star_signs")
    _check_fields(data, {"enabled", "options"}, "star_signs")
    enabled = _boolean(_field(data, "enabled", "star_signs"), "star_signs.enabled")
    options = _array(_field(data, "options", "star_signs"), "star_signs.options")
    if enabled and not options:
        raise PresetError("star_signs.options must not be empty when enabled")
    signs = []
    seen = set()
    for index, value in enumerate(options):
        location = f"star_signs.options[{index}]"
        entry = _object(value, location)
        _check_fields(entry, {"name", "effect", "weight", "weighted_effects"}, location)
        name = _string(_field(entry, "name", location), f"{location}.name")
        _unique_name(name, seen, "star signs")
        effect = _markup(_field(entry, "effect", location), f"{location}.effect")
        weight = _integer(_field(entry, "weight", location), f"{location}.weight", 1)
        weighted_effect = None
        if "weighted_effects" in entry:
            entries = _array(entry["weighted_effects"], f"{location}.weighted_effects")
            if not entries:
                raise PresetError(f"{location}.weighted_effects must not be empty")
            effects = []
            for effect_index, value in enumerate(entries):
                effect_location = f"{location}.weighted_effects[{effect_index}]"
                item = _object(value, effect_location)
                _check_fields(item, {"effect", "weight"}, effect_location)
                effects.append(SetValue(
                    _markup(_field(item, "effect", effect_location), f"{effect_location}.effect"),
                    _integer(_field(item, "weight", effect_location), f"{effect_location}.weight", 1),
                ))
            weighted_effect = WeightedSet(effects)
        signs.append(SetValue(StarSign(name, effect, weighted_effect), weight))
    return enabled, WeightedSet(signs) if signs else None


def _load_preset(path):
    try:
        raw = path.read_bytes()
        data = _object(json.loads(raw.decode("utf-8")), "preset")
        _check_fields(data, {
            "name", "races", "point_buy", "stats", "talents", "star_signs", "starting_exp",
        }, "preset")
        signs_enabled, signs = _load_star_signs(_field(data, "star_signs", "preset"))
        return RulesPreset(
            name=_string(_field(data, "name", "preset"), "preset.name"),
            fingerprint=hashlib.sha256(raw).hexdigest(),
            races=_load_races(_field(data, "races", "preset")),
            point_buy=_load_point_buy(_field(data, "point_buy", "preset")),
            stats=_load_stats(_field(data, "stats", "preset")),
            talents=_load_talents(_field(data, "talents", "preset")),
            star_signs_enabled=signs_enabled,
            star_signs=signs,
            starting_exp=_integer(_field(data, "starting_exp", "preset"), "preset.starting_exp"),
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, PresetError) as exc:
        raise PresetError(f"{path.name}: {exc}") from exc


def load_presets():
    paths = sorted(PRESETS_DIR.glob("*.json"))
    if not paths:
        raise PresetError(f"No preset JSON files found in {PRESETS_DIR}")
    presets = []
    seen = set()
    for path in paths:
        preset = _load_preset(path)
        _unique_name(preset.name, seen, "presets")
        presets.append(preset)
    return presets
