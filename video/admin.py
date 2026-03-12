from django.contrib import admin
from .models import (
    Category, 
    Genre, 
    Content, 
    Movie, 
    Series, 
    Season, 
    Episode, 
    VideoQuality, 
    VideoFile, 
    UserProfile, 
    WatchHistory, 
    Download,
    Movie_Part,
    )

# note all inline are attach(added) to there foreignkey related models
 
#inline for Movie_Part in Movie
class Movie_partInline(admin.StackedInline):
    model = Movie_Part
    extra = 1

# Inline for Seasons in Series
class SeasonInline(admin.StackedInline):
    model = Season
    extra = 1

# Inline for Episodes in Seasons
class EpisodeInline(admin.StackedInline):
    model = Episode
    extra = 1

# Inline for WatchHistory in UserProfile
class WatchHistoryInline(admin.StackedInline):
    model = WatchHistory
    extra = 1

# Inline for Download in UserProfile
class DownloadInline(admin.StackedInline):
    model = Download
    extra = 1

# Inline for VideoFile in UserProfile
class VideoFileInline(admin.StackedInline):
    model = VideoFile
    extra = 1

# Admin for Series with Seasons inline
class SeriesAdmin(admin.ModelAdmin):
    inlines = [SeasonInline]
    
# Admin for Episode with Seasons inline
class EpisodeAdmin(admin.ModelAdmin):
    inlines = [VideoFileInline]

# Admin for Season with Episodes inline
class SeasonAdmin(admin.ModelAdmin):
    inlines = [EpisodeInline]

# Admin for Movie_part with Video_file inline
class Movie_partAdmin(admin.ModelAdmin):
    inlines = [VideoFileInline]
    
# Admin for Movie with Movie_Part inline
class MovieAdmine(admin.ModelAdmin):
    inlines = [Movie_partInline]

# Admin for UserProfile with WatchHistory and Download inlines
class UserProfileAdmin(admin.ModelAdmin):
    inlines = [WatchHistoryInline, DownloadInline]

# Registering models
admin.site.register(Category)
admin.site.register(Genre)
admin.site.register(Content)
admin.site.register(Movie, MovieAdmine)
admin.site.register(Movie_Part, Movie_partAdmin)
admin.site.register(Series, SeriesAdmin)
admin.site.register(Season, SeasonAdmin)
admin.site.register(Episode, EpisodeAdmin)
admin.site.register(VideoQuality)
admin.site.register(VideoFile)
admin.site.register(UserProfile, UserProfileAdmin)