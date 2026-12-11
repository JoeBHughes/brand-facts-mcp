"""Try the checks without an AI tool. Run: py try_tools.py"""

import json

import brand_checks as bc

brand = bc.load_brand()
draft = ("TideWell is the most secure note app on Android, and our revolutionary search "
         "is seamless! Over 2 million people love it. Pro is just $8 a month.")
print("Draft:\n" + draft + "\n")
print(json.dumps(bc.check_draft(brand, draft), indent=2))
print("\nClaim check:")
print(json.dumps(bc.check_claim(brand, "Tidewell Pro costs $8 per month, billed annually."), indent=2))
print(json.dumps(bc.check_claim(brand, "More than 2 million people use Tidewell Notes."), indent=2))
