# Warhammer Fantasy Roleplay Character Creator

Customizable character creator for Warhammer Fantasy Roleplay.

## Web app

Use Python 3.11 to install the web app dependencies and run it locally:

```powershell
python -m pip install -r web\requirements.txt
python -m streamlit run web\app.py
```

## Project structure

- `web/app.py` contains the Streamlit interface and session flow.
- `web/components.py` and `web/report.py` render the interface and HTML summary.
- `presets/` contains the active rules and game data as JSON files.
- `wfrp/data/` retains the original data definitions for reference; the app
  uses the selected preset instead.
- `wfrp/models/` and `wfrp/stats.py` contain the character models and roll rules.
- `wfrp/presets.py` loads and validates the preset files.
- `wfrp/randomness.py` derives independent random streams from the seed.

## Rules presets

Select a preset on the introduction screen alongside the seed. **Old Baseline**
contains the existing rules. To add another preset, copy
`presets/old_baseline.json`, give the copy a unique `name`, and edit it. Each
UTF-8 `.json` file in `presets/` is available to all users of that deployment.
For Streamlit Community Cloud, commit and deploy the new file; users cannot
upload presets through the app.

- `races` lists selectable races in display order. Each race has a random
  selection `weight`, `characteristics`, `attributes`, `size`, and `wounds`.
  The keys in the two stat objects are the displayed labels. For example, use
  `FATE`, `RES`, `EXTRA`, and `MOVE`, or replace `RES` and `EXTRA` with `FORT`
  and its own value. Weights must be positive integers.
- `point_buy` sets `points`, `min_per_stat`, and `max_per_stat`.
- `stats` configures the number of rolled values and sets, the minimum and
  maximum set values, replacement costs for particular 2d10 results, guaranteed
  high rolls, and whether to show the sum and value of each set. An empty
  `guaranteed_high_rolls` array disables the high-roll requirement. The
  `min_value_of_stats_set_without_high_rolls` minimum applies when the set's
  cost equals its sum, matching Old Baseline's original rule. Results still use
  2d10. Invalid or impractical constraints can prevent a set being generated;
  the app reports an error after 100,000 attempts.
- `talents` is the complete ordered list of random talents, each with a `name`
  and `description` (which may be empty). The number of pairs offered is capped
  by the available talents and by the existing limit of five.
- `star_signs.enabled` controls whether the star-sign page is included.
  `options` lists the signs, their displayed effects and random-selection
  weights. Optional `weighted_effects` define seeded outcomes such as the
  Witchling Star. When disabled, `options` may be an empty array.
- `starting_exp` sets the starting experience shown in the summary.

Size, wounds, and star-sign effects may use the Rich color markup shown in the
baseline file. The app displays an error if a preset is missing required data
or contains invalid values. Changes to a file apply to newly started characters;
each character keeps its selected preset for its session.

### Deploy to Streamlit Community Cloud

1. Push the repository to GitHub as a **private** repository and connect it to
   Streamlit Community Cloud. Apps deployed from public repositories are
   public by default.
2. Create an app, select the repository and branch, and set the main file to
   `web/app.py`. In advanced settings, select Python 3.11.
3. Deploy the app. Community Cloud uses the `web/requirements.txt` file.
4. Verify the app is private in its sharing settings and invite viewers by
   email. A public repository remains public even if the app is private.

Characters are kept in per-user session state on the server. Download the HTML
result before closing the session; the app does not persist characters.

Enter an optional, case-sensitive text seed on the introduction screen, or
leave it blank to generate one. Leading and trailing spaces are ignored. The
seed, algorithm version, and preset name appear on screen and in the downloaded
summary. The summary also includes the preset file's SHA-256 fingerprint. Keep
an unchanged copy of the preset to reproduce results: the same seed, preset,
talent count, app algorithm, and Python version reproduce the stat sets, talent deck, and
Witchling Star effect. Editing even whitespace changes the fingerprint.
Random race and star-sign suggestions are independent of the seed.

The talents screen generates two options per requested talent. Rerolls never
repeat a talent already rolled in the same character session: each reroll
takes the next talent from the seeded deck, regardless of which option was
discarded. Reroll history is listed in the summary and downloaded HTML. This
history resets with the session and is not tamper-proof.
