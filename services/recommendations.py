RECOMMENDATION_RULES = {
    "attendance": {
        1: "Discuss attendance patterns and possible barriers.",
        2: "Prioritize a supportive meeting to understand attendance difficulties."
    },
    "examination": {
        1: "Review challenging academic topics and consider revision sessions.",
        2: "Consider individualized mentoring or remedial instruction."
    },
    "assignment": {
        1: "Review pending assignments and provide reminders.",
        2: "Discuss assignment barriers and consider an achievable completion plan."
    }
}

def generate_recommendations(indicator_scores):
    recommendations = []

    for indicator, score in indicator_scores.items():
        if score > 0:
            recommendations.append(
                RECOMMENDATION_RULES[indicator][score]
            )

    if not recommendations:
        recommendations.append(
            "Continue routine academic monitoring."
        )

    return recommendations
