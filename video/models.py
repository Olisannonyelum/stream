from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User
import exiftool
# from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    CATEGORY_CHOICES = [
        ('feature_films', 'Feature Films'),
        ('short_films', 'Short Films'),
        ('independent_films', 'Independent Films (Indie)'),
        ('blockbusters', 'Blockbusters'),
        ('cult_films', 'Cult Films'),
        ('animated_films', 'Animated Films'),
        ('live_action_films', 'Live-Action Films'),
        ('documentaries', 'Documentaries'),
        ('experimental_films', 'Experimental Films'),
        ('musicals', 'Musicals'),
        ('silent_films', 'Silent Films'),
        ('remakes_reboots', 'Remakes and Reboots'),
        ('sequels_franchises', 'Sequel and Franchise Films'),
]
    name = models.CharField(max_length=50, choices= CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class Genre(models.Model):
    GENRE_CHOICES = [
        ('action', 'Action'),
        ('comedy', 'Comedy'),
        ('drama', 'Drama'),
        ('horror', 'Horror'),
        ('romance', 'Romance'),
        ('thriller', 'Thriller'),
        ('sci-fi', 'Sci-Fi'),
        ('fantasy', 'Fantasy'),
        ('documentary', 'Documentary'),
    ]
    name = models.CharField(max_length=50, choices=GENRE_CHOICES)
    
    def __str__(self):
        return self.name

class Content(models.Model):
    CONTENT_TYPES = [
        ('movie', 'Movie'),
        ('series', 'TV Series'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_date = models.DateField()
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPES)
    genres = models.ManyToManyField(Genre)
    categories = models.ManyToManyField(Category)
    poster = models.ImageField(upload_to='posters/')
    backdrop = models.ImageField(upload_to='backdrops/')
    age_rating = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_content_type_display()})"

# below is the two classification of movie's move and series

class Movie(models.Model):
    content = models.OneToOneField(Content, on_delete=models.CASCADE, primary_key=True, related_name='movie')
    has_parts = models.BooleanField(default=False, blank=True)
    duration = models.DurationField()
    
    
    def __str__(self):
        return self.content.title
    
    # this is the little modification i did by introducint movie_parts
    
class Movie_Part(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='movie_parts')
    part_number = models.PositiveIntegerField()
    duration = models.DurationField()
    title = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ('movie', 'part_number')
        '''
            means that, in the movie_Parts model, Django will enforce that for each Movie, 
            the part_number must be unique. In other words, you cannot have two Movie_Parts 
            with the same part_number for the same Movie.
            in your Movie_Part model's Meta class means that for each movie, the part number must be unique.
            You cannot have two parts with the same part_number for the same
            
            The unique_together = ('movie', 'part_number') constraint only applies to the Movie_Part model.
            It does not create a relationship between models; it only ensures that, within the Movie_Part 
            table, you cannot have two rows with the same combination of movie and part_number.
        '''
        
    def __str__(self):
        return f"{self.movie.content.title} - Part {self.part_number}"
    # this is the little modification i did by introducint movie_parts
    

class Series(models.Model):
    content = models.OneToOneField(Content, on_delete=models.CASCADE, primary_key=True, related_name='series')
    
    def __str__(self):
        return self.content.title

class Season(models.Model):
    series = models.ForeignKey(Series, on_delete=models.CASCADE, related_name='seasons')
    season_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ('series', 'season_number')
    
    def __str__(self):
        return f"{self.series.content.title} - Season {self.season_number}"

class Episode(models.Model):
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='episodes')
    episode_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duration = models.DurationField()
    release_date = models.DateField()
    
    class Meta:
        unique_together = ('season', 'episode_number')
        '''
        For a given Series, the season_number must be unique.
    
        You cannot have two Season objects with the same season_number for the same Series.  
             
             
        '''
    
    def __str__(self):
        return f"{self.season.series.content.title} S{self.season.season_number}E{self.episode_number} - {self.title}"

class VideoQuality(models.Model):
    QUALITY_CHOICES = [
        ('HD', 'HD'),
        ('4K', '4K'),
        ('SD', 'SD'),
    ]
    RESOLUTION_CHOICES = [
        ('1920x1080', '1920x1080'),
        ('3840x2160', '3840x2160'),
        ('1280x720', '1280x720'),
    ]
    name = models.CharField(max_length=20, choices=QUALITY_CHOICES)  # e.g., 'HD', '4K', 'SD'
    resolution = models.CharField(max_length=20, choices=RESOLUTION_CHOICES)  # e.g., '1920x1080'
    
    def __str__(self):
        return self.name




class VideoFile(models.Model):
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='videos')
    
    # Specific relationships (only one should be set)
    movie_part = models.ForeignKey(
        Movie_Part, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='video_files'
    )
    episode = models.ForeignKey(
        Episode, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='video_files'
    )
    
    class Meta:
        constraints = [
            models.CheckConstraint(
                check=(
                    models.Q(movie_part__isnull=True, episode__isnull=False) | 
                    models.Q(movie_part__isnull=False, episode__isnull=True) |
                    models.Q(movie_part__isnull=True, episode__isnull=True)
                ),
                name='only_one_relationship'
            )
        ]
    
    '''  
    NOTE:
        I change this to OneToOneField relationship 
        because one episode should have one video 
    '''
    quality = models.ForeignKey(VideoQuality, on_delete=models.PROTECT)
    file = models.FileField(upload_to='videos/')
    # file_size = models.PositiveIntegerField(blank=True, null=True)  # in bytes
    file_size = models.CharField(max_length=10, blank=True, null=True)
    duration = models.DurationField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.episode:
            return f"{self.episode} ({self.quality})"
        return f"{self.content.title} ({self.quality})"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    watch_history = models.ManyToManyField(VideoFile, through='WatchHistory', related_name='watched_by_users')
    downloaded_content = models.ManyToManyField(VideoFile, through='Download', related_name='downloaded_by_users')
    """
        from the above if you decide note to make use of the model argument 'through' then we have to 
        
    """
    """
        by specifyin unique values, django avoids generating the same reverse accessor name (userprofile_set) for both rlationship resoving the conflict
        since both relationships are many-to-many, to thesame model (videofile)
    """
class WatchHistory(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    video = models.ForeignKey(VideoFile, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    progress = models.DurationField()
    completed = models.BooleanField(default=False)

class Download(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    video = models.ForeignKey(VideoFile, on_delete=models.CASCADE)
    downloaded_at = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    
    

'''                     this is where i define all my signals               '''   
import subprocess, re 

@receiver(signal=pre_save, sender=VideoFile)
def my_fileseize_handler(sender, **kwargs):
    instance = (kwargs.get('instance'))
    if instance.file is not None:
        pattern = r'\d+\w+'
        
        print('the file is ',path:=instance.file.path)
        COMMUNICATE = subprocess.Popen(f'du -h {instance.file.path}', shell = True, stdout = subprocess.PIPE, stderr = subprocess.PIPE)
        STDOUT, STDERR = COMMUNICATE.communicate()
        STDOUT = STDOUT.decode()
        print('------------------------', STDOUT)
        STDOUT = re.search(pattern, STDOUT)
        print(SIZE:=STDOUT.group(),'--------------------------')
        
        # print(instance.file)
        # with exiftool.ExifTool() as et:
        #     metadata = et.execute_json(instance.file)[0]
        #     print(metadata)
        # FileSize = str(instance.file.size)
        # print(FileSize:=FileSize[:3]+"MB",'at video.models')
        # print(FileSize)
        instance.file_size = SIZE
        
    
  
  
  
  
  
  
  
  
  
  
  
  
  
  
  
  
    
'''
Yes, the WatchHistory model is called an intermediate model because it 
serves as a bridge between two models: UserProfile and VideoFile. It explicitly 
add additional fields to store metadata about the relationship.

1. Relates Two Models:

WatchHistory has ForeignKey fields to both UserProfile and VideoFile, linking these two models.
This makes it the "middleman" or "intermediate" model in the many-to-many relationship.
        class WatchHistory(models.Model):
        user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
        video = models.ForeignKey(VideoFile, on_delete=models.CASCADE)
        
2. Stores Additional Data:

Unlike a simple many-to-many relationship, WatchHistory allows you to store extra information about the relationship, such as:
1 timestamp: When the video was watched.
2 progress: How far the user has watched the video.
3 completed: Whether the user finished watching the video.


3. Used with through:

The through='WatchHistory' argument in the ManyToManyField 
tells Django to use the WatchHistory model as the intermediate 
table for the watch_history relationship.

watch_history = models.ManyToManyField(VideoFile, through='WatchHistory', related_name='watched_by_users')


Explicit Control:

By using an intermediate model, you gain full control over the relationship and can query or manipulate it directly.


'''



'''
Without through (Basic M2M)
python
# Simple but limited - only stores user_id and video_id
downloaded_content = models.ManyToManyField(VideoFile)
Django automatically creates a hidden junction table with just two columns:
# userprofile_id	videofile_id

by making use of an intermediate like whatchhistory we have 
WatchHistory Model Structure field to make use 
python
class WatchHistory(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    video = models.ForeignKey(VideoFile, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)  # When watched
    progress = models.DurationField()  # e.g., "00:12:30" (12 mins 30 secs)
    completed = models.BooleanField(default=False)  # Fully watched?
Database Table Example (watch_history):

id	user_id	video_id	timestamp	progress	completed
1	1	5	2024-03-20 14:30:00	00:12:30	False
2	1	8	2024-03-21 09:15:00	00:45:00	True


What Happens Without the Intermediate Model:
Automatic Join Table:

Django will create a hidden join table (e.g., userprofile_watch_history) to manage the many-to-many relationship between UserProfile and VideoFile.
No Additional Fields:

You cannot store extra information about the relationship, such as timestamp, progress, or completed.
Simpler Queries:

You can directly add or remove relationships without dealing with an intermediate model:

'''