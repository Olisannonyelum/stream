from rest_framework  import serializers
from rest_framework.reverse import reverse


from .models import (
    VideoFile, 
    Movie, 
    Series, 
    Season, 
    Episode,
    Season,
    Content,
    Movie_Part
)


# this PublicInline class is create for use of all model i intended to make use 
# a modelserializer but i decided to make use of this, a regular serializer so as 
# to accumudet all the model that is to be pass into it and serializer it

class PublicInline(serializers.Serializer):
    series = serializers.CharField(read_only =True)
    movie = serializers.CharField(read_only =True)
    # description = serializers.CharField(read_only =True)
    # release_date = serializers.DateField(read_only =True)
    # content_type = serializers.CharField(read_only =True)
    # genres = serializers.CharField(read_only =True)
    # categories = serializers.CharField(read_only =True)
    # # poster = serializers.ImageField(read_only =True)
    # # backdrop = serializers.ImageField(read_only =True)
    # age_rating = serializers.CharField(read_only =True)
    # created_at = serializers.DateTimeField(read_only =True)
    # updated_at = serializers.DateTimeField(read_only =True)
    
    
    

class InlineSerialzer(serializers.Serializer):
    title = serializers.CharField
    description = serializers.CharField()
    release_date= serializers.DateField






#for videofile
class VideoSerializer(serializers.ModelSerializer):
    # poster_path_series = serializers.SerializerMethodField(read_only=True)     
    # poster_path_movie = serializers.SerializerMethodField(read_only=True)    
    contentInline = serializers.CharField(source='content.genres')
    file = serializers.CharField(source='file.name')
    url_to_video = serializers.HyperlinkedIdentityField(
        view_name = 'video',
        lookup_field = 'pk'
    )
    url_to_download = serializers.HyperlinkedIdentityField(
        view_name = 'video_download',
        lookup_field = 'pk'
    )
    content = InlineSerialzer()
    class Meta:
        model = VideoFile
        fields =[
            'file',
            'content',
            'contentInline',
            'url_to_video',
            'url_to_download'
            # "poster_path_series",
            # 'poster_path_movie'
        ]
        read_only_fields = ['file_size', 'created_at']
        
    # def get_poster_path_series(self, obj):
    #     if hasattr(obj.episode, 'season'):
    #         pk = obj.episode.season.series.content_id
    #         request = self.context['request']
    #     else:
    #         return None
        
    # def get_poster_path_movie(self, obj):
    #     pk = obj.movie_part.movie.content.id
    #     request = self.context['request']
        


        
    #    for move 
class MovieSerializer(serializers.ModelSerializer):
    # content = PublicInline()
    title = title = serializers.CharField(max_length=200, source='content.title')
    poster_path = serializers.SerializerMethodField(read_only=True)
    to_movies = serializers.HyperlinkedIdentityField(
        view_name ='list_specific_movie',
        lookup_field = 'pk'
    )
    class Meta:
        model = Movie
        fields = [
            # 'content',
            'title',
            'has_parts',
            'duration',
            'to_movies',
            'poster_path',
            
            
        ]
    def get_poster_path(self, obj):
        pk = obj.content_id # or pk = obj.content.id 
        print(pk)
        request = self.context.get('request')
        return reverse('poster', kwargs={'pk':pk}, request=request)
        
        
        
        # for movie_part                   
class Movie_Part_Serializer(serializers.ModelSerializer):
    # to_video1 = serializers.HyperlinkedIdentityField(
    #     view_name = 'specific_video',
    #     lookup_field = 'pk'
    # )
    poster_path = serializers.SerializerMethodField(read_only=True)
    to_video = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Movie_Part
        fields = [
            'movie',
            'part_number',
            # 'duration',
            'title',
            'to_video',
            # 'to_video1'
            'poster_path'
        ]
        
    def get_to_video(self, obj):
        id = obj.id
        request = self.context['request']
        lookups = {
            'pk':id,
            'on':'movie'
            }
        return reverse('specific_video', kwargs=lookups, request=request)
    
    def get_poster_path(self, obj):
        pk = obj.movie.content.id
        request = self.context['request']
        return reverse('poster',kwargs={'pk':pk}, request=request)
                
        
        
        # for series
class SeriesSerializer(serializers.ModelSerializer):
    # content = PublicInline()
    seasons = serializers.SerializerMethodField(read_only=True)
    title = title = serializers.CharField(max_length=200, source='content.title')
    poster = serializers.ImageField(source='content.poster')
    poster_path = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Series
        fields = [
            # 'content',
            'title',
            'seasons',
            # 'episode'
            'poster',
            'poster_path'
        ]
    def get_poster_path(self, obj):
        pk = obj.content_id # or pk = obj.content.id 
        print(pk)
        request = self.context.get('request')
        return reverse('poster', kwargs={'pk':pk}, request=request)
    '''
    the idea here is that i passing the serias pk as the lookup  so that 
    the view picking it up will make a query search base on the series pk,
    since the season model is related to series and it have i built in field of 
    series_id then we can modifies the get_queryset to only retrive data base on the 
    pk lookup pass 
    '''
    def get_seasons(self, obj):
        request = self.context.get('request')
        lookup_field = {'pk':obj.pk}
        return reverse('list_specific_season', request=request, kwargs=lookup_field)
        

# for season
class SeasonSerializer(serializers.ModelSerializer):
    # seasons = serializers.SerializerMethodField(read_only=True)
    # seasons = PublicInline(source='Season', many=True, read_only=True)
    poster = serializers.ImageField(source='series.content.poster')
    poster_path = serializers.SerializerMethodField(read_only=True)
    episode = serializers.HyperlinkedIdentityField(
        view_name = 'list_specific_episodes',
        lookup_field = 'pk'
        
    )
    class Meta:
        model = Season
        fields = [
            'title',
            # 'series',
            'season_number',
            'episode',
            'poster',
            'poster_path'
            
        ]
    def get_poster_path(self, obj):
        pk = obj.series.content_id # or pk = obj.content.id 
        print(pk)
        request = self.context.get('request')
        return reverse('poster', kwargs={'pk':pk}, request=request)
        
        
        # for episode
class EpisodeSerializer(serializers.ModelSerializer):
    # seasons = serializers.SerializerMethodField(read_only=True)
    # seasons = PublicInline(source='Season', many=True, read_only=True)
    # video = serializers.HyperlinkedIdentityField(
    #     view_name = 'specific_video',
    #     lookup_field = 'pk'
    # )
    poster_path = serializers.SerializerMethodField(read_only=True)
    to_video = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Episode
        fields = [
            'season',
            'title',
            'episode_number',
            'description',
            'release_date',
            'to_video',
            'poster_path'
        ]    
        
    def get_to_video(self, obj):
        id = obj.id
        request = self.context['request']
        lookups = {
            'pk':id,
            'on':'series'
            }
        return reverse('specific_video', kwargs=lookups, request=request)
    
    def get_poster_path(self, obj):
        pk = obj.season.series.content_id # or pk = obj.content.id 
        print(pk)
        request = self.context.get('request')
        return reverse('poster', kwargs={'pk':pk}, request=request)
