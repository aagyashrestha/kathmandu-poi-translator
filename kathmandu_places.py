import requests
import pandas as pd
import time

# Overpass servers to try
servers = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter"
]

# Define queries for each category
queries = {
    "Hospitals/Health Centers": """
    [out:json];
    (
      node["amenity"="hospital"](27.65,85.25,27.75,85.40);
      node["amenity"="clinic"](27.65,85.25,27.75,85.40);
      node["amenity"="doctor"](27.65,85.25,27.75,85.40);
      node["amenity"="pharmacy"](27.65,85.25,27.75,85.40);
      node["healthcare"="hospital"](27.65,85.25,27.75,85.40);
    );
    out;
    """,
    "Educational Institutions": """
    [out:json];
    (
      node["amenity"="school"](27.65,85.25,27.75,85.40);
      node["amenity"="university"](27.65,85.25,27.75,85.40);
      node["amenity"="college"](27.65,85.25,27.75,85.40);
      node["amenity"="kindergarten"](27.65,85.25,27.75,85.40);
    );
    out;
    """,
    "Tourist Attractions": """
    [out:json];
    (
      node["tourism"="attraction"](27.65,85.25,27.75,85.40);
      node["tourism"="museum"](27.65,85.25,27.75,85.40);
      node["leisure"="park"](27.65,85.25,27.75,85.40);
      node["leisure"="garden"](27.65,85.25,27.75,85.40);
      node["tourism"="viewpoint"](27.65,85.25,27.75,85.40);
      node["amenity"="place_of_worship"](27.65,85.25,27.75,85.40);
    );
    out;
    """
}

# Function to fetch data with retries
def fetch_overpass_data(query):
    for server in servers:
        for attempt in range(3):
            try:
                response = requests.get(server, params={"data": query}, timeout=60)
                response.raise_for_status()
                data = response.json()
                return data
            except (requests.exceptions.RequestException, ValueError) as e:
                print(f"⚠️ Attempt {attempt+1} failed for server {server}. Retrying...")
                time.sleep(5)
    print("Failed to fetch data after multiple attempts.")
    return None

# List to hold all places
all_places = []

# Loop through each category
for category, query in queries.items():
    print(f"Fetching {category}...")
    data = fetch_overpass_data(query)
    if not data:
        continue
    for element in data.get("elements", []):
        name = element.get("tags", {}).get("name", "Unknown")
        lat = element.get("lat")
        lon = element.get("lon")
        place_type = next(
            (v for k, v in element.get("tags", {}).items() if k in ["amenity","tourism","leisure","healthcare"]),
            "Unknown"
        )
        all_places.append({
            "Name": name,
            "Latitude": lat,
            "Longitude": lon,
            "Type": place_type,
            "Category": category
        })

# Create DataFrame and save to Excel
df = pd.DataFrame(all_places)
df.to_excel("kathmandu_places.xlsx", index=False)
print("Data saved in kathmandu_places.xlsx")
