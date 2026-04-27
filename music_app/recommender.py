import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import CountVectorizer
from .models import Song

def personalized_recommendation(user, songs, likes, history):

    data = []
    for song in songs:
        data.append({
            'id': song.id,
            'features': f"{song.title} {song.artist} {song.genre}"
        })

    df = pd.DataFrame(data)

    if df.empty:
        return []

    cv = CountVectorizer()
    matrix = cv.fit_transform(df['features'])

    similarity = cosine_similarity(matrix)

    liked_ids = [like.song.id for like in likes]

    if not liked_ids:
        return df['id'].tolist()[:5]

    scores = []

    for i, song_id in enumerate(df['id']):
        score = 0
        for liked_id in liked_ids:
            idx_list = df[df['id'] == liked_id].index
            if len(idx_list) > 0:
                idx = idx_list[0]
                score += similarity[i][idx]
        scores.append((song_id, score))

    scores = sorted(scores, key=lambda x: x[1], reverse=True)

    recommended_ids = [i[0] for i in scores[:5]]

    return recommended_ids


def get_recommendations(song_id, user, likes, history):
    song = Song.objects.get(id=song_id)

    recommended_songs = Song.objects.filter(
        genre=song.genre
    ) | Song.objects.filter(
        artist=song.artist
    )

    recommended_songs = recommended_songs.exclude(id=song.id).distinct()

    return recommended_songs