from random import Random, randint


NUMBER_OF_STATS = 10
NUMBER_OF_STATS_SET = 3
MIN_VALUE_OF_STATS_SET = 105
MIN_VALUE_OF_STATS_SET_WITHOUT_HIGH_ROLLS = 108
MAX_VALUE_OF_STATS_SET = 130
ADDITIONAL_COST_FOR_STATS = {
    20: 22,
    19: 20,
}
GUARANTEED_HIGH_ROLLS = [18, 19, 20]
POINT_BUY = 105
SHOW_STAT_VALUES = True
STARTING_EXP = 300


def compute_value_of_stats(stats):
    return sum(
        stat if stat not in ADDITIONAL_COST_FOR_STATS else ADDITIONAL_COST_FOR_STATS[stat]
        for stat in stats
    )


def is_stat_set_valid(result):
    has_high_rolls = any(stat in GUARANTEED_HIGH_ROLLS for stat in result)
    if not has_high_rolls:
        return False
    if sum(result) == compute_value_of_stats(result):
        return MIN_VALUE_OF_STATS_SET_WITHOUT_HIGH_ROLLS <= compute_value_of_stats(result) <= MAX_VALUE_OF_STATS_SET
    return MIN_VALUE_OF_STATS_SET <= compute_value_of_stats(result) <= MAX_VALUE_OF_STATS_SET


def get_set_of_stats(rng: Random | None = None):
    roll = rng.randint if rng is not None else randint
    result = []
    while not is_stat_set_valid(result):
        result = [roll(1, 10) + roll(1, 10) for _ in range(NUMBER_OF_STATS)]
    return result
