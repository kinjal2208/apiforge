def calculate_scores(response_time, status_code, response_size_kb):
    # -------- Speed Score (0–40) --------
    if response_time < 0.3:
        speed_score = 40
    elif response_time < 0.7:
        speed_score = 30
    elif response_time < 1.5:
        speed_score = 20
    else:
        speed_score = 10

    # -------- Availability Score (0–30) --------
    if 200 <= status_code < 300:
        availability_score = 30
    elif 300 <= status_code < 400:
        availability_score = 20
    elif 400 <= status_code < 500:
        availability_score = 10
    else:
        availability_score = 0

    # -------- Efficiency Score (0–30) --------
    if response_size_kb < 100:
        efficiency_score = 30
    elif response_size_kb < 500:
        efficiency_score = 20
    else:
        efficiency_score = 10

    total_score = speed_score + availability_score + efficiency_score

    # -------- Performance Grade --------
    if total_score >= 90:
        grade = "A"
    elif total_score >= 75:
        grade = "B"
    elif total_score >= 60:
        grade = "C"
    else:
        grade = "D"

    return {
        "speed_score": speed_score,
        "availability_score": availability_score,
        "efficiency_score": efficiency_score,
        "total_score": total_score,
        "performance_grade": grade
    }