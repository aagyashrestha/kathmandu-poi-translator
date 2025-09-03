import pandas as pd
import re
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from tqdm import tqdm

# -----------------------------
# Load Excel
# -----------------------------
input_file = "kathmandu_places_translated.xlsx"
output_file = "kathmandu_places_translated_transliterated.xlsx"

df = pd.read_excel(input_file)

# -----------------------------
# Create new column for transliteration
# -----------------------------
df["Transliterated Name"] = df["Name"].copy()  # will be updated with transliteration

# -----------------------------
# Detect Nepali / Devanagari
# -----------------------------
def is_nepali(text):
    return bool(re.search(r'[\u0900-\u097F]', str(text)))

# -----------------------------
# Transliterate function
# -----------------------------
def transliterate_name(text):
    try:
        return transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)
    except Exception:
        return text  # fallback if any error occurs

# -----------------------------
# Transliterate in batches
# -----------------------------
batch_size = 50
nepali_rows = [(i, name) for i, name in enumerate(df["Name"]) if is_nepali(name) and str(name).lower() != "unknown"]

for start in tqdm(range(0, len(nepali_rows), batch_size), desc="Transliterating batches"):
    batch = nepali_rows[start:start+batch_size]
    indices = [idx for idx, _ in batch]
    names = [name for _, name in batch]

    # Transliterate each name in batch
    transliterations = [transliterate_name(name) for name in names]

    # Map back to DataFrame
    for idx, tr_name in zip(indices, transliterations):
        df.at[idx, "Transliterated Name"] = tr_name

# -----------------------------
# Save Excel
# -----------------------------
df.to_excel(output_file, index=False)
print(f"Transliterations saved in {output_file}")
