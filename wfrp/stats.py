from dataclasses import dataclass
from random import Random, randint


@dataclass(frozen=True)
class StatsRules:
    number_of_stats: int
    number_of_stats_set: int
    min_value_of_stats_set: int
    min_value_of_stats_set_without_high_rolls: int
    max_value_of_stats_set: int
    additional_cost_for_stats: dict[int, int]
    guaranteed_high_rolls: tuple[int, ...]
    show_stat_values: bool


def compute_value_of_stats(stats, rules: StatsRules):
    return sum(rules.additional_cost_for_stats.get(stat, stat) for stat in stats)


def is_stat_set_valid(result, rules: StatsRules):
    has_high_rolls = any(stat in rules.guaranteed_high_rolls for stat in result)
    if rules.guaranteed_high_rolls and not has_high_rolls:
        return False
    value = compute_value_of_stats(result, rules)
    minimum = (
        rules.min_value_of_stats_set_without_high_rolls
        if sum(result) == value
        else rules.min_value_of_stats_set
    )
    return minimum <= value <= rules.max_value_of_stats_set


def get_set_of_stats(rules: StatsRules, rng: Random | None = None):
    roll = rng.randint if rng is not None else randint
    for _ in range(100_000):
        result = [roll(1, 10) + roll(1, 10) for _ in range(rules.number_of_stats)]
        if is_stat_set_valid(result, rules):
            return result
    raise RuntimeError(
        "Could not generate a valid stat set after 100,000 attempts. "
        "Check the preset's stat rules."
    )
