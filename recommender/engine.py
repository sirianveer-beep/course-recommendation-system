import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from django.core.cache import cache
from courses.models import Course
from users.models import CourseEnrollment as Enrollment


def build_course_dataframe():
    courses = Course.objects.select_related('category').all()
    data = []
    for c in courses:
        combined = f"{c.title} {c.description} {c.tags} {c.category.name} {c.level}"
        data.append({'id': c.id, 'title': c.title, 'combined': combined})
    return pd.DataFrame(data)


def get_tfidf_matrix(df):
    # Try to get from cache first
    cached = cache.get('tfidf_matrix')
    if cached:
        return cached['vectorizer'], cached['matrix']

    # Build fresh and cache for 1 hour
    vectorizer = TfidfVectorizer(stop_words='english')
    matrix = vectorizer.fit_transform(df['combined'])
    cache.set('tfidf_matrix', {'vectorizer': vectorizer, 'matrix': matrix}, timeout=3600)
    return vectorizer, matrix


def get_recommendations(user_interests: str, skill_level: str, top_n: int = 6):
    df = build_course_dataframe()
    if df.empty:
        return []

    vectorizer, tfidf_matrix = get_tfidf_matrix(df)

    user_profile = f"{user_interests} {skill_level}"
    user_vec = vectorizer.transform([user_profile])
    scores = cosine_similarity(user_vec, tfidf_matrix).flatten()
    top_indices = scores.argsort()[::-1][:top_n]
    top_ids = df.iloc[top_indices]['id'].tolist()

    courses = Course.objects.filter(id__in=top_ids)
    return courses


def get_collaborative_recommendations(user, top_n=6):
    # Try cache first
    cache_key = f'collab_recs_{user.id}'
    cached = cache.get(cache_key)
    if cached:
        return cached

    enrolled_ids = Enrollment.objects.filter(user=user).values_list('course_id', flat=True)
    if not enrolled_ids:
        return []

    similar_users = Enrollment.objects.filter(
        course_id__in=enrolled_ids
    ).exclude(user=user).values_list('user_id', flat=True)

    recommended_ids = Enrollment.objects.filter(
        user_id__in=similar_users
    ).exclude(course_id__in=enrolled_ids).values_list('course_id', flat=True).distinct()[:top_n]

    result = list(Course.objects.filter(id__in=recommended_ids))
    cache.set(cache_key, result, timeout=3600)
    return result