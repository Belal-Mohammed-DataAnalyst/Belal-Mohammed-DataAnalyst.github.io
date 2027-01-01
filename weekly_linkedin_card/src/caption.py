from weekly_linkedin_card.config import BRAND_NAME, LINKEDIN_PROFILE_URL
from weekly_linkedin_card.data.questions import Question


TOPIC_HASHTAGS = {
    "SQL": ("#SQL", "#SQLTips"),
    "Dimensional modeling": ("#DataModeling", "#DataWarehouse"),
    "DAX": ("#PowerBI", "#DAX"),
    "Data quality": ("#DataQuality", "#DataGovernance"),
    "Statistical pitfalls": ("#Statistics", "#Analytics"),
    "Semantic models": ("#SemanticLayer", "#PowerBI"),
    "KPI design": ("#KPIDesign", "#DataStorytelling"),
    "Data warehousing": ("#DataWarehousing", "#DataModeling"),
}


def create_hashtags(question: Question) -> str:
    hashtags = ("#BusinessIntelligence", "#DataAnalytics") + TOPIC_HASHTAGS[question.topic]
    return " ".join(hashtags)


def create_caption(question: Question) -> str:
    steps = "\n".join(
        f"{index}. {step}" for index, step in enumerate(question.steps, start=1)
    )
    return (
        f"{question.question}\n\n"
        f"{question.answer}\n\n"
        f"How to think about it:\n{steps}\n\n"
        f"BI example: {question.example}\n\n"
        f"Takeaway: {question.takeaway}\n\n"
        f"Connect with me on LinkedIn: {LINKEDIN_PROFILE_URL}\n\n"
        f"{create_hashtags(question)}\n\n"
        f"— {BRAND_NAME}"
    )
