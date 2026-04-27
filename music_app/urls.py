from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('recommend/<int:song_id>/', views.recommend, name='recommend'),
    path('register/', views.register, name='register'),

    path('playlist/create/', views.create_playlist, name='create_playlist'),
  
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/songs/', views.song_list),
    path('like/<int:id>/', views.like_song, name='like_song'),
    path('playlist/<int:id>/', views.add_to_playlist, name='add_to_playlist'),
    path('api/like/', views.like_song_api),
    path('api/create-playlist/', views.create_playlist_api),
    path('api/add-to-playlist/', views.add_to_playlist_api),
    path('api/playlists/', views.get_playlists_api),
    path('api/register/', views.register_api),
    path('api/recommend/<int:song_id>/', views.recommend_songs),

]
