import csv
import requests
import time

API_KEY = "87cf1695-906d-4b03-a4e9-d0d94b713d3d"  # <-- Replace with your BabelNet API key
INPUT_CSV = "context.csv"
OUTPUT_CSV = "glossary_with_synids.csv"

# Map your column language codes to BabelNet language codes if needed
LANG_MAP = {
    "glossary_en": "EN",
    "glossary_de": "DE",
    "glossary_fr": "FR",
    "glossary_pl": "PL",
    "glossary_nl": "NL",
    "glossary_sv": "SV",
    "glossary_hi": "HI",
    "glossary_ne": "NE",
    "glossary_si": "SI",
}

def get_babelnet_synids(word, lang):
    url = "https://babelnet.io/v7/getSynsets"
    params = {
        "lemma": word,
        "searchLang": lang,
        "key": API_KEY
    }
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return [item["id"] for item in data]
        else:
            print(f"Error for word '{word}' ({lang}): {response.status_code} {response.text}")
            return []
    except Exception as e:
        print(f"Exception for word '{word}' ({lang}): {e}")
        return []

with open(INPUT_CSV, newline='', encoding="utf-8") as infile, \
     open(OUTPUT_CSV, "w", newline='', encoding="utf-8") as outfile:

    # Detect delimiter (tab or comma)
    sample = infile.read(1024)
    delimiter = '\t' if '\t' in sample else ','
    infile.seek(0)
    reader = csv.DictReader(infile, delimiter=delimiter)
    fieldnames = reader.fieldnames.copy()

    # Add new columns for each language's synid
    synid_columns = []
    for col in fieldnames:
        if col.startswith("glossary_"):
            synid_col = f"{col}_synids"
            synid_columns.append(synid_col)
            if synid_col not in fieldnames:
                fieldnames.append(synid_col)

    writer = csv.DictWriter(outfile, fieldnames=fieldnames, delimiter=delimiter)
    writer.writeheader()

    for row in reader:
        for col in LANG_MAP:
            word = row.get(col, "").strip()
            if word:
                synids = get_babelnet_synids(word, LANG_MAP[col])
                row[f"{col}_synids"] = ";".join(synids)
                time.sleep(1)  # Respect BabelNet API rate limits
            else:
                row[f"{col}_synids"] = ""
        writer.writerow(row)

print(f"Done! Output written to {OUTPUT_CSV}")