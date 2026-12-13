"""backend/.env.example lists the settings, as it says it does.

It says it names every setting the backend and the interview worker read, and
the README sends people to it for them. The settings added since (the daily
email limit, the email timeout, the background jobs, retention, three models,
how long a sign-in lasts) never reached it, so a .env copied from it couldn't
show them.
"""
import re
from pathlib import Path

from app.core.config import Settings

EXAMPLE = Path(__file__).resolve().parents[1] / ".env.example"
# Nothing uses HOST, PORT or EMBEDDING_MODEL, and ALGORITHM isn't for
# changing: it signs every sign-in. The file names the four.
LEFT_OUT = {"host", "port", "embedding_model", "algorithm"}


def test_every_setting_is_listed_but_the_four_it_names():
    text = EXAMPLE.read_text(encoding="utf-8")
    listed = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", text, re.M))
    fields = set(Settings.model_fields)
    assert LEFT_OUT <= fields, LEFT_OUT - fields
    missing = sorted(name.upper() for name in fields - LEFT_OUT if name.upper() not in listed)
    assert not missing, missing
    header = text.split("\n\n", 1)[0]
    assert all(name.upper() in header for name in LEFT_OUT), header


def test_a_settings_file_copied_from_it_loads():
    # The tests' own environment sets a few settings, which win; the site's
    # address isn't one of them, so it shows the file was read.
    assert Settings(_env_file=EXAMPLE).frontend_url == "http://localhost:3006"
