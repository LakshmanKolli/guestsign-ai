"""
GuestSign AI - the shared test questions.

One place for every question, so all programs use the same tests.
"""

from test_runner import TESTS

# Extra questions added in Step 2. (question, kind, words that must appear)
EXTRA_TESTS = [
    ("Where can I do laundry?", "answer", ["ground", "laundry"]),
    ("Do you have Wi-Fi?", "answer", ["free", "wi-fi"]),
    ("Can my friend visit at 11 PM?", "answer", ["10 pm", "registered"]),
    ("How much to replace a lost key card?", "answer", ["$5"]),
]
ALL_TESTS = TESTS + EXTRA_TESTS

# Which rule SHOULD be retrieved for each question. None = no rule covers it.
EXPECTED_RULE = {
    "What time is check-out?": "R03",
    "Can I bring my dog?": "R02",
    "How much is late check-out?": "R03",
    "Is it okay to play music at midnight?": "R01",
    "What happens if someone smokes in the room?": "R04",
    "Can I bring 3 cats?": "R02",
    "I'll check out at noon, is that okay?": "R03",
    "Can I leave my truck in the lot overnight?": "R05",
    "How much does parking cost?": "R05",
    "Where can I do laundry?": "R18",
    "Do you have Wi-Fi?": "R06",
    "Can my friend visit at 11 PM?": "R09",
    "How much to replace a lost key card?": "R13",
}

# Day 2: questions worded the way real guests talk, with NO shared words.
# These are where word matching struggles and meaning search should shine.
MEANING_QUESTIONS = [
    ("Are animals allowed?", "R02"),
    ("Can my puppy stay with me?", "R02"),
    ("Is it okay to be loud at night?", "R01"),
    ("Where do I charge my electric car?", "R24"),
    ("Can I keep my bike in my room?", "R29"),
    ("Who can come see me in my room late in the evening?", "R09"),
]
