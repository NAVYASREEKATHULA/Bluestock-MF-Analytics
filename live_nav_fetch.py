
import requests
import pandas as pd
from pathlib import Path

# MFAPI scheme codes
schemes = {
    "HDFC_Top_100": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841"
}

# Output folder
OUTPUT_DIR = Path(__file__).resolve().parent / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

all_nav_data = []

for scheme_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching {scheme_name}...")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        for record in result.get("data", []):
            all_nav_data.append({
                "scheme_name": scheme_name,
                "scheme_code": scheme_code,
                "date": record["date"],
                "nav": record["nav"]
            })

        print(f"Successfully fetched {len(result.get('data', []))} records.")

    except (requests.RequestException, ValueError, KeyError) as error:
        print(f"Failed to fetch {scheme_name}: {error}")

# Save combined NAV data
if all_nav_data:

    nav_df = pd.DataFrame(all_nav_data)

    output_file = OUTPUT_DIR / "live_nav_data.csv"

    nav_df.to_csv(output_file, index=False)

    print("\nNAV DATA FETCH SUMMARY")
    print("Total records:", len(nav_df))
    print("Schemes fetched:", nav_df["scheme_name"].nunique())
    print("Saved to:", output_file)

else:
    print("\nNo NAV data was fetched.")
