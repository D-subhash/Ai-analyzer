def analyze_sessions(sessions):
    if not sessions:
        return {"message": "No data available"}

    total_hours = sum(s.duration for s in sessions) / 60
    avg_productivity = sum(s.productivity for s in sessions) / len(sessions)

    # Find peak hour
    hours = {}
    for s in sessions:
        hour = s.start_time.hour
        hours[hour] = hours.get(hour, 0) + s.productivity

    peak_hour = max(hours, key=hours.get)

    burnout_score = min((total_hours / 40) + (10 - avg_productivity)/10, 1)

    return {
        "total_hours": round(total_hours, 2),
        "average_productivity": round(avg_productivity, 2),
        "peak_focus_hour": peak_hour,
        "burnout_risk": round(burnout_score, 2)
    }
