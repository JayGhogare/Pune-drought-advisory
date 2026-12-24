def get_level(pred_code, rain_pct_anom):
    """Model class, escalated when the monsoon rainfall deficit is large."""
    if pred_code == 2 or rain_pct_anom <= -25.0:
        return "HIGH"
    if pred_code == 1 or rain_pct_anom <= -10.0:
        return "MODERATE"
    return "LOW"


def get_village_level(rain_pct_anom, soil_z):
    """Villages: rainfall deficit or dry soil, each against the village's own 2001-2026 record."""
    if rain_pct_anom <= -25.0:
        return "HIGH"
    if rain_pct_anom <= -10.0:
        return "MODERATE"
    if soil_z <= -0.85:
        return "WATCH"
    return "LOW"