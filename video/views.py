from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.mixins import ListModelMixin
from rest_framework import status
from django.http import StreamingHttpResponse
# from rest_framework.pagination import LimitOffsetPagination
from .custom_pagination import StandardResultsSetPagination
import os
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from rest_framework.generics import (
    ListAPIView,
    RetrieveAPIView,
    GenericAPIView
)
from .models import (
    VideoFile, 
    Movie, 
    Series, 
    Episode,
    Season,
    Content,
    Movie_Part
)
from .serializers import (VideoSerializer, 
    MovieSerializer, 
    SeriesSerializer,
    EpisodeSerializer,
    SeasonSerializer,
    Movie_Part_Serializer
)

# Create your views here.

# views.py




class ListVideo(ListAPIView):#url vidoe/
    queryset = VideoFile.objects.all()
    serializer_class = VideoSerializer
    
    
class ListMovies(ListAPIView):#url movies/
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    pagination_class = StandardResultsSetPagination
    
class ListSeries(ListAPIView):#url series/
    queryset = Series.objects.all()
    serializer_class = SeriesSerializer
    pagination_class = StandardResultsSetPagination

class ListSeasons(ListAPIView):#url season/
    queryset = Season.objects.all()
    serializer_class = SeasonSerializer
    # def get_queryset(self, *args, **kwargs):
    #     qs = super().get_queryset()
        
        
    
class ListEpisodes(ListAPIView):#url episode/
    queryset = Episode.objects.all()
    serializer_class = EpisodeSerializer
    
    

class SpecificVideo(RetrieveAPIView):#url specific_video/<int:pk>/<str:on>/
    queryset = VideoFile.objects.all()
    serializer_class = VideoSerializer
    lookup_field = 'pk'
    
    '''NOTE: this retrieve is a built in function in the  retrieveAPIView i modifie it to make retrieve 
    an instance of the videofile but this time note base on the pk of the instance but on the pk of it 
    related model episode
    
    NOTE: the pk of the related field is pass from the url generated from the episode serializer
    chack the serializer
    '''
    
    def retrieve(self, request, *args, **kwargs):
        print(kwargs)
        # file = get_object_or_404(VideoFile, episode_id=kwargs.get('pk'))
        # file = VideoFile.objects.get(episode_id=kwargs.get('pk'))
        # print(file.file.url)
        if 'movie' in kwargs['on']:
            # print(True)
            instance = get_object_or_404(VideoFile, movie_part_id=kwargs.get('pk'))
            # instance = VideoFile.objects.get(movie_part_id=kwargs.get('pk'))
        else:
            instance = get_object_or_404(VideoFile, episode_id=kwargs.get('pk'))
            # instance = VideoFile.objects.get(episode_id=kwargs.get('pk'))
            
        # instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

# for list all movie part in a given movie instance 
class List_specific_movie(ListAPIView): #url  list_specific_movie/<int:pk>/
    queryset = Movie_Part.objects.all()
    serializer_class = Movie_Part_Serializer
    lookup_field = 'pk'
    
    def get_queryset(self):
        print(pk:=self.kwargs['pk'])
        qs = super().get_queryset()
        qs = qs.filter(movie_id=pk)
        return qs
        


    ###############################
            # APIView
    ###############################
    
class List_specific_seasons(#url list_specific_seasons/<int:pk>/
    GenericAPIView,
    ListModelMixin
    ):
    queryset = Season.objects.all()
    serializer_class =SeasonSerializer
    lookup_field = ''
    
    
    def get_queryset(self):
        qs = super().get_queryset()
        qs = qs.filter(series_id=self.lookup_field)
        return qs
    
    def get(self, request, *args, **kwargs):
        print(kwargs)
        self.lookup_field = kwargs.get('pk')
        return self.list(request, *args, **kwargs)
    
    
class List_specific_episodes(#url list_specific_episodes/<int:pk>/',
    GenericAPIView,
    ListModelMixin
    ):
    queryset = Episode.objects.all()
    serializer_class =EpisodeSerializer
    lookup_field = ''
    
    
    def get_queryset(self):
        qs = super().get_queryset()
        qs = qs.filter(season_id=self.lookup_field)
        return qs
    
    def get(self, request, *args, **kwargs):
        print(kwargs)
        self.lookup_field = kwargs.get('pk')
        return self.list(request, *args, **kwargs)
    
    
#####################################################    
# view for handling videos streaming and images poster, and downloading
#####################################################
    
class VideoStreamView(APIView):
    def get(self, request, pk):
        try:
            video = VideoFile.objects.get(pk=pk)
            return FileResponse(video.file.open(), content_type='video/mp4')
        except VideoFile.DoesNotExist:
            raise Http404("Video not found")
        
      
      
class VideoDownloadView(APIView):
    def get(self, request, pk):
        try:
            video = VideoFile.objects.get(pk=pk)
            filename = video.file.name
            return FileResponse(video.file.open(), content_type='video/mp4', as_attachment=True, filename=filename)
    
        except VideoFile.DoesNotExist:
            raise Http404("Video not found")
        
  
'''The view takes a filename parameter (you can use a different identifier if needed).
It checks if the file exists; if not, it raises a 404 error.
It uses FileResponse with as_attachment=True so the browser/app will download the file instead of playing it.
You should secure this endpoint (e.g., authentication, permissions) and validate the filename to prevent directory traversal attacks.'''  
  
    
'''FileResponse is a Django class used to send files (such as videos, images, or documents) as HTTP responses to the client. Here’s what the parameters mean:

open(video_path, 'rb'): Opens the file at the given path in binary read mode. This is the file you want to send to the user.
as_attachment=True: Tells the browser to download the file instead of displaying it. The user will see a download dialog.
filename=filename: Sets the name of the file that the user will see when downloading.
So, FileResponse(open(video_path, 'rb'), as_attachment=True, filename=filename) streams the file to the client as a downloadable attachment with the specified filename.'''   
        
        
        
'''
    def get(self, request, *args, **kwargs):
        # Get the primary key from the URL
        pk = kwargs.get('pk')
        try:
            # Fetch the video file from the database
            video = VideoFile.objects.get(pk=pk)
            file_path = video.file.path  # Use the absolute file path

            # Define a generator to stream the file in chunks
            def file_iterator(file_path, chunk_size=8192):
                with open(file_path, 'rb') as f:
                    while True:
                        chunk = f.read(chunk_size)
                        if not chunk:
                            break
                        yield chunk

            # Create a StreamingHttpResponse to stream the video
            response = StreamingHttpResponse(
                file_iterator(file_path),
                content_type='video/mp4'
            )
            response['Content-Disposition'] = f'inline; filename="{os.path.basename(file_path)}"'
            return response

        except VideoFile.DoesNotExist:
            return Response({"error": "Video not found"}, status=404)
'''
####################################
# this view handle poster desplaying
####################################

class PosterRender(APIView):
    def get(self, request, pk):
        try:
            instance = Content.objects.get(pk=pk)
            return FileResponse(instance.poster.file.open(), content_type='image/jpeg')
        except VideoFile.DoesNotExist:
            raise Http404("poster no found")
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
   
    
    '''for downloading in my kivy app
    import os
import requests

def download_video(url, filename):
    response = requests.get(url, stream=True)
    if response.status_code == 200:
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=1024):
                f.write(chunk)
        return filename
    else:
        print("Failed to download video")
        return None

class VideoStreamApp(MDApp):
    def on_start(self):
        video_url = 'http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4'
        local_file = os.path.join(self.user_data_dir, 'BigBuckBunny.mp4')
        if not os.path.exists(local_file):
            download_video(video_url, local_file)
        self.root.ids.video_player.source = local_file
    '''
