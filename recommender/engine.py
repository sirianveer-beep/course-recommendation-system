import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from courses.models import Course, Enrollment


def build_course_dataframe():
    courses = Course.objects.select_related('category').all()
    data = []
    for c in courses:
        combined = f"{c.title} {c.description} {c.tags} {c.category.name} {c.level}"
        data.append({'id': c.id, 'title': c.title, 'combined': combined})
    return pd.DataFrame(data)


def get_recommendations(user_interests: str, skill_level: str, top_n: int = 6):
    df = build_course_dataframe()
    if df.empty:
        return []

    user_query = f"{user_interests} {skill_level}"
    corpus = list(df['combined']) + [user_query]

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(corpus)

    user_vector = tfidf_matrix[-1]
    course_vectors = tfidf_matrix[:-1]
    similarities = cosine_similarity(user_vector, course_vectors).flatten()

    df['score'] = similarities
    top_courses = df.sort_values('score', ascending=False).head(top_n)

    recommended_ids = list(top_courses['id'])
    courses = {c.id: c for c in Course.objects.filter(id__in=recommended_ids)}
    return [courses[cid] for cid in recommended_ids if cid in courses]


def get_collaborative_recommendations(user, top_n: int = 6):
    # FIX: was importing from users.models.CourseEnrollment (does not exist).
    # The correct model is courses.models.Enrollment.
    from django.db.models import Count

    user_courses = set(
        Enrollment.objects.filter(user=user).values_list('course_id', flat=True)
    )
    if not user_courses:
        return []

    similar_users = (
        Enrollment.objects
        .filter(course_id__in=user_courses)
        .exclude(user=user)
        .values_list('user_id', flat=True)
        .distinct()
    )

    recommended = (
        Enrollment.objects
        .filter(user_id__in=similar_users)
        .exclude(course_id__in=user_courses)
        .values('course_id')
        .annotate(count=Count('course_id'))
        .order_by('-count')[:top_n]
    )

    course_ids = [r['course_id'] for r in recommended]
    return list(Course.objects.filter(id__in=course_ids))
