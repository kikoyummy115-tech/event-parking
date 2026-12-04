from app.models.expert_model import Knowledge

def recommend_solution(user_question):

    knowledge_items = Knowledge.query.all()

    question_words = set(
        user_question.lower().split()
    )

    results = []

    for item in knowledge_items:

        searchable_text = (
            item.title + " " +
            item.content + " " +
            (item.keywords or "")
        ).lower()

        knowledge_words = set(
            searchable_text.split()
        )

        matched_words = (
            question_words & knowledge_words
        )

        score = len(matched_words)

        if score > 0:
            results.append({
                "title": item.title,
                "solution": item.content,
                "score": score
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:5]