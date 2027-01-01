
import requests
import pandas as pd
from pathlib import Path

# ==================================================
# 1. PROJECT PATH CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==================================================
# 2. MFAPI SCHEME CODES
# ==================================================

schemes = {
    "HDFC_Top_100": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841"
}

all_nav_data = []
failed_schemes = []

# ==================================================
# 3. FETCH LATEST NAV DATA
# ==================================================

for scheme_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching {scheme_name}...")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()
        records = result.get("data", [])

        if not records:
            raise ValueError("No NAV records returned.")

        # Latest NAV record only
        latest_record = records[0]

        all_nav_data.append({
            "scheme_name": scheme_name,
            "amfi_code": scheme_code,
            "date": latest_record["date"],
            "nav": float(latest_record["nav"])
        })

        print(
            f"Latest NAV: {latest_record['nav']} "
            f"| Date: {latest_record['date']}"
        )

    except (requests.RequestException, ValueError, KeyError) as error:
        failed_schemes.append(scheme_name)
        print(f"Failed: {error}")

# ==================================================
# 4. SAVE LIVE NAV DATA
# ==================================================

if failed_schemes:
    raise RuntimeError(
        f"Some schemes failed: {failed_schemes}. "
        "No new live NAV file saved."
    )

if len(all_nav_data) != len(schemes):
    raise RuntimeError("Not all schemes were fetched.")

nav_df = pd.DataFrame(all_nav_data)

output_file = OUTPUT_DIR / "live_nav_data.csv"

nav_df.to_csv(output_file, index=False)

print("\nLIVE NAV FETCH SUMMARY")
print("-" * 45)
print("Schemes fetched:", len(nav_df))
print("Records fetched:", len(nav_df))
print("Saved to:", output_file)
print("\nNAV FETCH COMPLETED SUCCESSFULLY!")
