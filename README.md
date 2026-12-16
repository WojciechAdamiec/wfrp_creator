# Warhammer Fantasy Roleplay Character Creator

Customizable character creator for warhammer fantasy roleplay 4th edition.

## Web app

Use Python 3.11 to install the web app dependencies and run it locally:

```powershell
python -m pip install -r web\requirements.txt
python -m streamlit run web\app.py
```

## Project structure

- `web/app.py` contains the Streamlit interface and session flow.
- `web/components.py` and `web/report.py` render the interface and HTML summary.
- `wfrp/data/` contains the races, star signs, and random talents.
- `wfrp/models/` and `wfrp/stats.py` contain the character models and roll rules.
- `wfrp/randomness.py` derives independent random streams from the seed.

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
seed and algorithm version appear on screen and in the downloaded summary.
The same seed, talent count, app data, and Python version reproduce the stat
sets, talent deck, and Witchling Star effect. Random race and star-sign
suggestions are independent of the seed.

The talents screen generates two options per requested talent. Rerolls never
repeat a talent already rolled in the same character session: each reroll
takes the next talent from the seeded deck, regardless of which option was
discarded. Reroll history is listed in the summary and downloaded HTML. This
history resets with the session and is not tamper-proof.
