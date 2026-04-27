from django.shortcuts import render, get_object_or_404
from .models import Song
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect
from .models import Like
from .models import Playlist, PlaylistSong
from .models import History, Playlist,ListeningHistory
from django.contrib.auth.decorators import login_required
from .recommender import personalized_recommendation
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import SongSerializer
from .recommender import get_recommendations
from .forms import SongForm
from django.db.models import Q
from django.contrib.auth.models import User
from rest_framework.decorators import api_view
from django.http import JsonResponse
import json
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes


def home(request):
    query = request.GET.get('q')
    genre = request.GET.get('genre')

    songs = Song.objects.all()

    if query:
        query = query.strip()

        songs = songs.filter(
            Q(title__icontains=query) |
            Q(artist__icontains=query) |
            Q(genre__icontains=query)
        )
        
    print("FINAL RESULT:", songs)

    return render(request, 'home.html', {'songs': songs})

def recommend(request, song_id):
    song = Song.objects.get(id=song_id)

    if request.user.is_authenticated:
        likes = []  # ya actual Like query
        history = []  # ya actual history query
    else:
        likes = []
        history = []

    recommended_songs = get_recommendations(song_id, request.user, likes, history)

    return render(request, 'recommend.html', {
        'songs': recommended_songs,
        'song': song
    })
 
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})

@login_required
def like_song(request, id):
    if request.user.is_authenticated:  
        song = Song.objects.get(id=id)
        Like.objects.get_or_create(user=request.user, song=song)
    return redirect('home')

def create_playlist(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        Playlist.objects.create(user=request.user, name=name)
        return redirect('home')
    return render(request, 'create_playlist.html')


@login_required
def add_to_playlist(request, id):
    song = Song.objects.get(id=id)
    playlist = Playlist.objects.filter(user=request.user).first()

    if playlist:
        PlaylistSong.objects.get_or_create(playlist=playlist, song=song)

    return redirect('home')

@login_required
def dashboard(request):
    likes = Like.objects.filter(user=request.user)
    history = History.objects.filter(user=request.user)
    playlists = Playlist.objects.filter(user=request.user)

    return render(request, 'dashboard.html', {
        'likes': likes,
        'history': history,
        'playlists': playlists
    })

def smart_recommend(request):
    songs = Song.objects.all()
    likes = Like.objects.filter(user=request.user)
    history = History.objects.filter(user=request.user)

    ids = personalized_recommendation(request.user, songs, likes, history)

    recommended_songs = Song.objects.filter(id__in=ids)

    return render(request, 'recommend.html', {'recommended_songs': recommended_songs})

def chatbot(request):
    query = request.GET.get('q')

    if "sad" in query:
        songs = Song.objects.filter(genre="sad")
    elif "romantic" in query:
        songs = Song.objects.filter(genre="romantic")
    else:
        songs = Song.objects.all()

    return render(request, 'chatbot.html', {'songs': songs})

@api_view(['GET'])
def song_list(request):
    songs = Song.objects.all()
    serializer = SongSerializer(songs, many=True)
    return Response(serializer.data)

def upload_song(request):
    if request.method == 'POST':
        form = SongForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = SongForm()

    return render(request, 'upload.html', {'form': form})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_song_api(request):
    user = request.user  
    song_id = request.data.get('song_id')

    song = Song.objects.get(id=song_id)

    Like.objects.get_or_create(user=user, song=song)

    return Response({"message": "Song liked!"})

# 🎵 Create Playlist
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_playlist_api(request):
    user = User.objects.first()  
    name = request.data.get('name')

    playlist = Playlist.objects.create(user=user, name=name)

    return Response({"id": playlist.id})


# ➕ Add Song to Playlist
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_playlist_api(request):
    playlist_id = request.data.get('playlist_id')
    song_id = request.data.get('song_id')

    playlist = Playlist.objects.get(id=playlist_id)
    song = Song.objects.get(id=song_id)

    PlaylistSong.objects.get_or_create(playlist=playlist, song=song)

    return Response({"message": "Added"})


@api_view(['GET'])
def get_playlists_api(request):
    playlists = Playlist.objects.all()

    data = []
    for p in playlists:
        songs = PlaylistSong.objects.filter(playlist=p)

        song_list = []
        for s in songs:
            song_list.append({
                "id": s.song.id,
                "title": s.song.title,
                "audio": s.song.audio_file.url,
                "image": s.song.image.url
            })

        data.append({
            "id": p.id,
            "name": p.name,
            "songs": song_list
        })

    return Response(data)

@api_view(['POST'])
def register_api(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = User.objects.create_user(username=username, password=password)

    return Response({"message": "User created"})

@api_view(['GET'])
def recommend_songs(request, song_id):
    try:
        song = Song.objects.get(id=song_id)

        # 🔥 SIMPLE LOGIC (same genre / artist)
        recommendations = Song.objects.filter(genre=song.genre).exclude(id=song.id)[:5]

        data = []
        for s in recommendations:
            data.append({
                "id": s.id,
                "title": s.title,
                "audio": s.audio_file.url,
                "image": s.image.url
            })

        return Response(data)

    except:
        return Response([])