from html import escape

from web.components import race_card, summary_sign_card, summary_stats_card, talent_card, talent_label
from wfrp.randomness import SEED_ALGORITHM


def make_report(character):
    preset = character["preset"]
    pairs = "".join(
        f'<h3>Talent {index} — choose one option</h3>'
        f'<div class="talent-pair">{talent_card(first)}{talent_card(second)}</div>'
        for index, (first, second) in enumerate(character["talents"], 1)
    ) or "<p>No random talents requested.</p>"
    discarded = "".join(
        f"<li>Talent {entry['pair']}, option {entry['option']}: "
        f"{escape(talent_label(entry['discarded']))} → "
        f"{escape(talent_label(entry['replacement']))}</li>"
        for entry in character["reroll_history"]
    )
    discarded = f"<ul>{discarded}</ul>" if discarded else "<p>None</p>"
    sign = (
        f'<h2>Star Sign</h2>{summary_sign_card(character["sign"])}'
        if character["sign"] is not None else ""
    )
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
<p>Preset: {escape(preset.name)}<br>Preset SHA-256: {preset.fingerprint}<br>
Seed: {escape(character["seed"])}<br>Algorithm: {SEED_ALGORITHM}</p>
<div class="overview">
<section><h2>Race</h2>{race_card(character["race"], False, color_values=True)}</section>
<section><h2>Stats</h2>{summary_stats_card(character)}</section>
<section>{sign}<h2>Starting Experience</h2><p>{preset.starting_exp} XP</p></section>
</div>
<section><h2>Random Talents</h2>{pairs}</section>
<section><h2>Discarded Talents</h2>{discarded}</section>
</main></body></html>"""
