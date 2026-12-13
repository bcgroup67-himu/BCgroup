
"""
KISAN AI - Climate Risk Detection

These are rule-based weather alerts, not AI predictions
or official climate warnings.
"""

CATEGORIES = {
    "heavy_rain": "Heavy rainfall",
    "flood": "Flood risk",
    "heat": "Extreme heat",
    "cold": "Cold wave",
    "dry_spell": "Dry spell",
    "wind": "Strong wind"
}

ORDER = {
    "low": 0,
    "medium": 1,
    "high": 2
}


def analyze(days: list[dict]) -> dict:
    alerts = []
    overview = {key: "low" for key in CATEGORIES}

    def add(kind, level, date, title, message, advice):
        alerts.append({
            "type": kind,
            "level": level,
            "date": date,
            "title": title,
            "message": message,
            "advice": advice
        })

        if ORDER[level] > ORDER[overview[kind]]:
            overview[kind] = level

    for day in days:
        rain = day["rain"] or 0
        tmax = day["tmax"]
        tmin = day["tmin"]
        wind = day["wind_max"] or 0

        if rain >= 25:
            level = "high" if rain >= 50 else "medium"

            add(
                "heavy_rain", level, day["date"],
                "Heavy rainfall expected",
                f"About {rain:.0f} mm of rain is forecast.",
                "Check field drainage and monitor local weather advisories."
            )

        if tmax is not None and tmax >= 35:
            level = "high" if tmax >= 38 else "medium"

            add(
                "heat", level, day["date"],
                "Heat stress risk",
                f"Daytime high of about {tmax:.0f}°C is forecast.",
                "Monitor crops and plan irrigation according to soil moisture."
            )

        if tmin is not None and tmin <= 2:
            level = "high" if tmin <= 0 else "medium"

            add(
                "cold", level, day["date"],
                "Cold or frost risk",
                f"Night low of about {tmin:.0f}°C is forecast.",
                "Monitor vulnerable crops and follow local frost-protection guidance."
            )

        if wind >= 40:
            level = "high" if wind >= 60 else "medium"

            add(
                "wind", level, day["date"],
                "Strong winds expected",
                f"Winds up to about {wind:.0f} km/h are forecast.",
                "Check crop supports and monitor local wind advisories."
            )

    # Three-day accumulated rainfall screening
    for i in range(len(days) - 2):
        total = sum(
            (day["rain"] or 0)
            for day in days[i:i + 3]
        )

        if total >= 60:
            level = "high" if total >= 100 else "medium"

            add(
                "flood", level, days[i]["date"],
                "Heavy accumulated rainfall watch",
                f"About {total:.0f} mm of rain is forecast over three days.",
                "Check drainage and monitor official local flood warnings."
            )
            break

    # Possible dry spell screening
    total_rain = sum((day["rain"] or 0) for day in days)

    valid_temps = [
        day["tmax"] for day in days
        if day["tmax"] is not None
    ]

    avg_temp = (
        sum(valid_temps) / len(valid_temps)
        if valid_temps else 0
    )

    if total_rain < 5 and avg_temp >= 30:
        add(
            "dry_spell", "medium", days[0]["date"],
            "Dry, warm week ahead",
            f"Only about {total_rain:.0f} mm of rain is forecast.",
            "Monitor soil moisture and plan water conservation."
        )

    alerts.sort(
        key=lambda alert: (
            -ORDER[alert["level"]],
            alert["date"]
        )
    )

    recommendations = []
    seen = set()

    for alert in alerts:
        advice = alert["advice"]

        if advice not in seen:
            seen.add(advice)
            recommendations.append(advice)

    if not recommendations:
        recommendations = [
            "No major threshold-based weather risks detected "
            "in this seven-day forecast."
        ]

    return {
        "overview": overview,
        "labels": CATEGORIES,
        "alerts": alerts,
        "recommendations": recommendations[:5]
    }
