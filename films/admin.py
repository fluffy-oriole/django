from django.contrib import admin
from films.models import Film, Genre, Purchase, Review, Director, Actor, Collection, Profile, FilmImages

@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ["name", "rating", "genre"]

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    pass

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["film", "author", "rate"]

@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = ["name", "birth_date"]

@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ["name", "birth_date"]

@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ["name"]

@admin.register(Profile)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ["user", "role"]
    def has_add_permission(self, request):
        return False

@admin.register(FilmImages)
class FilmImageAdmin(admin.ModelAdmin):
    list_display = ["film", "image"]

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ["user", "collection"]