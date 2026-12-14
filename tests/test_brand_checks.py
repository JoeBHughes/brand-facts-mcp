import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brand_checks as bc

BRAND = bc.load_brand()


def types(text):
    return {i["type"] for i in bc.check_draft(BRAND, text)["issues"]}


def test_clean_draft_passes():
    text = ("Tidewell Notes runs on Windows, macOS, iOS and the web. Your notes sync across "
            "devices and stay available offline.")
    assert bc.check_draft(BRAND, text)["passed"]


def test_catches_banned_word_and_claim():
    t = types("Tidewell is the most secure app, with seamless sync.")
    assert {"banned word", "banned claim"} <= t


def test_catches_unsupported_platform():
    assert "unsupported claim" in types("Tidewell now runs on Android.")


def test_catches_misspelled_name():
    assert "product name" in types("TideWell keeps your notes safe.")


def test_catches_unapproved_number():
    assert "unapproved number" in types("Over 2 million people use Tidewell.")


def test_price_needs_billing_terms():
    assert "pricing" in types("Tidewell Pro costs $8 per month.")
    assert "pricing" not in types("Tidewell Pro costs $8 per month, billed annually.")


def test_claim_support():
    assert bc.check_claim(BRAND, "Tidewell Pro costs $8 per month, billed annually.")["status"] == "supported"
    assert bc.check_claim(BRAND, "More than 2 million people use Tidewell Notes.")["status"] == "not supported"


def test_save_for_review(tmp_path):
    out = bc.save_for_review("Draft text", "LinkedIn post", folder=tmp_path)
    assert out["status"] == "waiting for human approval"
    assert "WAITING FOR HUMAN APPROVAL" in Path(out["saved"]).read_text(encoding="utf-8")


def test_dates_are_not_numbers():
    assert "unapproved number" not in types("Start a fresh Tidewell notebook on January 1, 2026.")
    assert "unapproved number" not in types("Plan the party for Dec. 23.")
    assert "unapproved number" in types("Skip the 47-item resolution list.")


def test_list_markers_are_not_numbers():
    assert "unapproved number" not in types("1. Open a new note.\n2. Say your list.\n4) Tap stop.")
    assert "unapproved number" in types("Save 2 hours a week.")


def test_lines_count_as_sentences():
    text = ("**Subject:** Gather every family recipe in one place\n\n"
            "Start a shared notebook and invite up to 25 relatives to add their holiday dishes.")
    assert "long sentence" not in types(text)
    text = 'Nobody asks, "Wait, who is bringing the cookies?"\n\nStart your shared notebook today.'
    assert "long sentence" not in types(text)


def test_catches_unsupported_speed_and_import_claims():
    assert "unsupported claim" in types("Everyone sees updates instantly.")
    assert "unsupported claim" in types("Capture ideas hands-free.")
    assert "unsupported claim" in types("Import your notebooks in minutes.")
    assert "unsupported claim" not in types("Your important notes stay available offline.")
