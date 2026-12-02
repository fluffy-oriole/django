"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf.urls.static import static
from django.urls import path, include
from films import views
from rest_framework.routers import DefaultRouter
from films.api import CollectionsViewset, FilmsImagesViewset, FilmsViewset, GenresViewset, ActorsViewset, DirectorsViewset, ReviewsViewset, ProfileViewSet, UsersViewset, PurchasesViewset
from django.conf import settings
from debug_toolbar.toolbar import debug_toolbar_urls


router = DefaultRouter()
router.register('films', FilmsViewset, basename='films')
router.register('genres', GenresViewset, basename='genres')
router.register('actors', ActorsViewset, basename='actors')
router.register('directors', DirectorsViewset, basename='directors')
router.register('reviews', ReviewsViewset, basename='reviews')
router.register('collections', CollectionsViewset, basename='collections')
router.register('profile', ProfileViewSet, basename='profile')
router.register('film-images', FilmsImagesViewset, basename='film-images')
router.register('users', UsersViewset, basename='users')
router.register('purchase', PurchasesViewset, basename='purchase')


urlpatterns = ([
    path('admin/', admin.site.urls),
    path('', views.ShowFilmsView.as_view()),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
+ debug_toolbar_urls()
)