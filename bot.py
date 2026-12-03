import os
import json
import time
import random
import requests

from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# ==========================================================
# CONFIG
# ==========================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
REPLICATE_API_KEY = os.getenv("REPLICATE_API_KEY")

OUTPUT_DIR = os.getenv(
    "OUTPUT_DIR",
    "./generated"
)

BRAND = "Infinite Horsepower"

STYLE = """
professional automotive photography,
award winning motorsports photography,
dramatic lighting,
ultra detailed,
8k,
commercial quality,
realistic,
high contrast,
cinematic
"""

os.makedirs(OUTPUT_DIR, exist_ok=True)

client = OpenAI(api_key=OPENAI_API_KEY)

# ==========================================================
# AUTOMOTIVE SEO TAGS
# ==========================================================

def default_tags():
    return [
        "turbo",
        "turbocharged",
        "supercharger",
        "horsepower",
        "boosted",
        "dragracing",
        "streetracing",
        "drifting",
        "burnout",
        "jdm",
        "musclecar",
        "supercar",
        "hypercar",
        "offroad",
        "offroading",
        "mudding",
        "liftedtruck",
        "4x4",
        "motorsports",
        "racecar",
        "sportbike",
        "superbike",
        "dirtbike",
        "carculture",
        "gearhead"
    ]

# ==========================================================
# AUTOMOTIVE SCENARIOS
# ==========================================================

SCENARIOS = [

    "a twin turbo Nissan GT-R launching at night",

    "a 2000 horsepower Toyota Supra making a full boost pull",

    "a supercharged Dodge Challenger performing a burnout",

    "a Ford Mustang drag car lifting the front wheels",

    "a bright orange McLaren speeding through mountain roads",

    "a Ferrari hypercar illuminated by city lights",

    "a Koenigsegg accelerating through a desert highway",

    "a Bugatti hypercar under dramatic storm clouds",

    "a drift car disappearing into thick tire smoke",

    "a Nissan Silvia entering a drift corner sideways",

    "a tandem drift battle between professional drivers",

    "a heavily modified Mitsubishi Evo attacking mountain roads",

    "a lineup of JDM legends beneath neon city lights",

    "a Toyota Supra and Nissan Skyline at a night meet",

    "a lifted diesel truck blasting through a mud pit",

    "an off road truck climbing a rocky mountain trail",

    "a Jeep rock crawling through extreme terrain",

    "a massive mud truck throwing mud high into the air",

    "a motocross rider flying over a dirt jump",

    "a dirt bike race through deep mud",

    "a superbike leaned over at full speed",

    "a custom sport bike cruising through downtown",

    "a garage packed with turbochargers and race engines",

    "a lineup of exotic supercars at a luxury event",

    "an underground street racing scene after heavy rain",

    "a professional drag strip illuminated at night",

    "a race team preparing a high horsepower car",

    "a mechanic installing a giant turbocharger",

    "a classic muscle car restored to perfection",

    "an automotive festival celebrating horsepower and speed"
]

# ==========================================================
# RANDOM SCENARIO
# ==========================================================

def random_scenario():
    return random.choice(SCENARIOS)

# ==========================================================
# GENERATE IMAGE
# ==========================================================

def generate_image(prompt):

    url = "https://api.replicate.com/v1/models/black-forest-labs/flux-schnell/predictions"

    headers = {
        "Authorization": f"Token {REPLICATE_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "input": {
            "prompt": prompt,
            "aspect_ratio": "16:9"
        }
    }

    print("Creating image...")

    response = requests.post(
        url,
        headers=headers,
        json=payload
    )

    response.raise_for_status()

    prediction_url = response.json()["urls"]["get"]

    while True:

        poll = requests.get(
            prediction_url,
            headers=headers
        )

        poll.raise_for_status()

        data = poll.json()

        status = data["status"]

        print("Image status:", status)

        if status == "succeeded":

            image_url = data["output"][0]

            filename = (
                datetime.now()
                .strftime("%Y%m%d_%H%M%S")
            )

            image_path = os.path.join(
                OUTPUT_DIR,
                f"{filename}.jpg"
            )

            image_data = requests.get(image_url).content

            with open(image_path, "wb") as f:
                f.write(image_data)

            return image_path

        if status == "failed":
            raise Exception("Image generation failed")

        time.sleep(3)

# ==========================================================
# GENERATE PRODUCT METADATA
# ==========================================================

def generate_metadata(scenario):

    prompt = f"""
Create Printify product metadata.

Scene:

{scenario}

Return ONLY valid JSON.

Format:

{{
  "title": "",
  "description": ""
}}

Rules:

- Automotive audience
- SEO optimized
- Product title under 80 characters
- Description suitable for posters,
  tshirts, canvas prints and garage decor
- Mention racing, horsepower,
  motorsports or automotive culture where appropriate
"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.8
    )

    try:

        metadata = json.loads(
            response.choices[0].message.content
        )

        metadata["tags"] = default_tags()

        return metadata

    except Exception:

        return {
            "title": "High Performance Automotive Artwork",
            "description": "Premium automotive artwork featuring speed, horsepower and motorsports culture.",
            "tags": default_tags()
        }

# ==========================================================
# SAVE METADATA
# ==========================================================

def save_metadata(image_path, metadata):

    metadata_path = image_path.replace(
        ".jpg",
        ".json"
    )

    with open(metadata_path, "w") as f:
        json.dump(
            metadata,
            f,
            indent=4
        )

    return metadata_path

# ==========================================================
# MAIN
# ==========================================================

def main():

    print("\n======================================")
    print("INFINITE HORSEPOWER ENGINE")
    print("======================================\n")

    scenario = random_scenario()

    print("Scenario:")
    print(scenario)

    image_prompt = (
        f"{scenario}, "
        f"{STYLE}"
    )

    image_path = generate_image(
        image_prompt
    )

    metadata = generate_metadata(
        scenario
    )

    metadata_path = save_metadata(
        image_path,
        metadata
    )

    print("\nSUCCESS\n")

    print("Image:")
    print(image_path)

    print("\nMetadata:")
    print(metadata_path)

    print("\nTitle:")
    print(metadata["title"])

    print("\nDescription:")
    print(metadata["description"])

    print("\nTags:")
    print(", ".join(metadata["tags"]))


if __name__ == "__main__":
    main()