from django.urls import path
from .views import (
    ListVideo, 
    ListMovies, 
    ListSeries,
    ListSeasons,
    ListEpisodes,
    SpecificVideo,
    List_specific_seasons,
    List_specific_episodes,
    VideoStreamView,
    PosterRender,
    List_specific_movie,
    VideoDownloadView
    
)

urlpatterns = [
    path('video/<int:pk>/', VideoStreamView.as_view(), name='video'),
    path('videodownload/<int:pk>/', VideoDownloadView.as_view(), name='video_download'),
    path('poster/<int:pk>/', PosterRender.as_view(), name='poster'),
    path('', ListVideo.as_view(), name='list_view'),
    path('movies/', ListMovies.as_view(), name='list_movies'),
    path('series/', ListSeries.as_view(), name='list_series'),
    path('season/', ListSeasons.as_view(), name='list_seasons'),
    path('episode/', ListEpisodes.as_view(), name='list_episodes'),
    path('list_specific_movie/<int:pk>/',List_specific_movie.as_view(), name='list_specific_movie'),
    path('list_specific_seasons/<int:pk>/',List_specific_seasons.as_view(), name='list_specific_season'),
    path('list_specific_episodes/<int:pk>/',List_specific_episodes.as_view(), name='list_specific_episodes'),
    path('specific_video/<int:pk>/<str:on>/',SpecificVideo.as_view(), name='specific_video'),
    
    
    
]