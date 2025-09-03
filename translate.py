import pandas as pd
import re
from transformers import MarianMTModel, MarianTokenizer
from tqdm import tqdm

# -----------------------------
# Load Excel
# -----------------------------
input_file = "kathmandu_places.xlsx"
output_file = "kathmandu_places_translated.xlsx"

df = pd.read_excel(input_file)
df["English Name"] = df["Name"].copy()  # default, will overwrite if translated

# -----------------------------
# Load MarianMT model for Nepali -> English
# -----------------------------
model_name = "Helsinki-NLP/opus-mt-mul-en"
tokenizer = MarianTokenizer.from_pretrained(model_name)
model = MarianMTModel.from_pretrained(model_name)

# -----------------------------
# Detect Nepali / Devanagari
# -----------------------------
def is_nepali(text):
    return bool(re.search(r'[\u0900-\u097F]', str(text)))

# -----------------------------
# Translate function
# -----------------------------
def translate(text):
    inputs = tokenizer(text, return_tensors="pt", padding=True)
    translated = model.generate(**inputs)
    return tokenizer.batch_decode(translated, skip_special_tokens=True)[0]

# -----------------------------
# Translate in batches for speed
# -----------------------------
batch_size = 50
nepali_rows = [(i, name) for i, name in enumerate(df["Name"]) if is_nepali(name) and str(name).lower() != "unknown"]

for start in tqdm(range(0, len(nepali_rows), batch_size), desc="Translating batches"):
    batch = nepali_rows[start:start+batch_size]
    indices = [idx for idx, _ in batch]
    names = [name for _, name in batch]

    # Translate each name in batch
    translations = [translate(name) for name in names]

    # Map back to DataFrame
    for idx, translation in zip(indices, translations):
        df.at[idx, "English Name"] = translation

# -----------------------------
# Save Excel
# -----------------------------
df.to_excel(output_file, index=False)
print(f"Translations saved in {output_file}")
