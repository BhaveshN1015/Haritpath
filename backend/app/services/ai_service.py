import json
from typing import Optional, Tuple
from groq import Groq
from app.core.config import settings
from app.services.calculator import get_metro_alternative, FACTORS

client = Groq(api_key=settings.GROQ_API_KEY)

PARSE_SYSTEM_PROMPT = """You are a carbon footprint and expense parser for an India-focused app called HaritPath.

Your job: Extract activities from the user's natural language message and return ONLY valid JSON.

Return this exact structure:
{
  "activities": [
    {
      "category": "transport|food|energy|shopping|other",
      "raw_description": "what the user said",
      "mode": "for transport: metro/bus/auto_cng/bike_petrol/car_petrol/car_diesel/car_cng/cab_petrol/cab_cng/walking/cycling/wfh",
      "distance_km": 0.0,
      "meal_type": "for food: veg/eggetarian/nonveg_chicken/nonveg_mutton/nonveg_fish/nonveg_beef",
      "meal_count": 1,
      "kwh": 0.0,
      "electricity_bill_inr": 0.0,
      "item_type": "for shopping: clothing_fast_fashion/clothing_quality/electronics_phone/electronics_laptop/electronics_small/general_per_1000_inr",
      "spend_inr": 0.0,
      "quantity": 1.0,
      "quantity_unit": "km|meal|kwh|item|inr|hours|kg"
    }
  ]
}

Rules:
- Only extract transport, food, energy, shopping activities
- For cab/Ola/Uber: use cab_petrol unless user says CNG
- For auto: use auto_cng
- If spend_inr is mentioned, include it
- For electricity bills in INR, set electricity_bill_inr field
- For AC usage in hours: 1.5T AC uses about 1.5 kWh/hr
- Return ONLY the JSON object, no markdown, no backticks, no explanation"""


def parse_chat_message(message: str, user_profile: dict) -> list:
    context = (
        f"User profile: City={user_profile.get('city', 'bengaluru')}, "
        f"Primary transport={user_profile.get('primary_transport', 'cab_petrol')}, "
        f"Diet={user_profile.get('diet_type', 'nonveg_occasional')}, "
        f"Commute distance={user_profile.get('commute_distance_km', 15)}km\n\n"
        f"User message: {message}"
    )
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1000,
        messages=[
            {"role": "system", "content": PARSE_SYSTEM_PROMPT},
            {"role": "user", "content": context},
        ],
    )
    raw = response.choices[0].message.content.strip()
    # Strip any accidental markdown fences
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    parsed = json.loads(raw.strip())
    return parsed.get("activities", [])


TIP_SYSTEM_PROMPT = """You are HaritPath's sustainability advisor — friendly, specific, India-focused.

Given a user's daily carbon and expense breakdown, give ONE specific actionable suggestion.
Rules:
- Lead with the money saving (rupee amount), carbon is the bonus
- Be specific: mention the exact mode, exact saving amount
- Keep it to 2-3 sentences maximum
- Mention monthly impact
- Use Indian context (metro, BEST bus, BMTC, auto, etc.)
- Give exactly ONE tip, not a list
- Tone: friendly colleague, not a lecturer"""


def generate_daily_tip(
    entries: list,
    profile: dict,
    today_total_co2: float,
    today_total_spend: float,
) -> Tuple[str, float]:
    if not entries:
        return ("Log your daily activities to get personalised money-saving tips!", 0.0)

    entries_text = "\n".join([
        f"- {e['category'].upper()}: {e['activity_label']} | Rs{e['spend_inr']} | {e['co2_kg']} kg CO2"
        for e in entries
    ])
    sorted_entries = sorted(entries, key=lambda x: x.get("co2_kg", 0), reverse=True)
    biggest = sorted_entries[0] if sorted_entries else None

    metro_alt = None
    for e in entries:
        if e["category"] == "transport" and e.get("mode") and e.get("distance_km"):
            alt = get_metro_alternative(e["mode"], e["distance_km"], profile.get("city", "other"))
            if alt:
                metro_alt = {**alt, "activity": e["activity_label"]}
                break

    context = (
        f"Today's log for {profile.get('name', 'User')} in {profile.get('city', 'India').title()}:\n"
        f"{entries_text}\n\n"
        f"Today total: Rs{today_total_spend} | {today_total_co2} kg CO2\n"
        f"Biggest emission: {biggest['activity_label'] if biggest else 'unknown'} "
        f"({biggest['co2_kg'] if biggest else 0} kg CO2)\n"
    )
    if metro_alt:
        context += (
            f"\nMetro alternative available: saves Rs{metro_alt['saving_per_trip_inr']}/trip, "
            f"{metro_alt['co2_saved_per_trip_kg']} kg CO2/trip, "
            f"Rs{metro_alt['monthly_saving_inr']}/month"
        )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=200,
        messages=[
            {"role": "system", "content": TIP_SYSTEM_PROMPT},
            {"role": "user", "content": context},
        ],
    )
    tip = response.choices[0].message.content.strip()
    monthly_saving = float(metro_alt["monthly_saving_inr"]) if metro_alt else 0.0
    return (tip, monthly_saving)


MONTHLY_INSIGHT_PROMPT = """You are HaritPath's monthly sustainability advisor.
Write a warm, encouraging 3-sentence monthly summary.
Sentence 1: Acknowledge their effort (days logged, total CO2).
Sentence 2: Highlight the best thing (biggest saving vs baseline).
Sentence 3: One specific focus area for next month (money-first framing).
Keep it personal, positive, practical. No bullet points."""


def generate_monthly_insight(summary: dict, profile: dict) -> str:
    context = (
        f"Monthly summary for {profile.get('name', 'User')} - {summary.get('month_label', 'this month')}:\n"
        f"Days logged: {summary.get('days_logged', 0)}/30\n"
        f"Total CO2: {summary.get('total_co2_kg', 0)} kg\n"
        f"Baseline CO2: {summary.get('baseline_co2_kg', 0)} kg\n"
        f"CO2 saved vs baseline: {summary.get('co2_saved_vs_baseline', 0)} kg\n"
        f"Total spend: Rs{summary.get('total_spend_inr', 0)}\n"
        f"Biggest emission category: {summary.get('top_emission_category', 'transport')}\n"
        f"City: {profile.get('city', 'India').title()}"
    )
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=200,
        messages=[
            {"role": "system", "content": MONTHLY_INSIGHT_PROMPT},
            {"role": "user", "content": context},
        ],
    )
    return response.choices[0].message.content.strip()