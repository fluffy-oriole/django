from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework import serializers, mixins
from films.models import Collection, Director, Film, FilmImages, Genre, Purchase, Review, Actor, Profile
from films.serializers import DirectorSerializer, FilmImagesSerializer, FilmSerializer, GenreSerializer, PurchaseSerializer, ReviewSerializer, ActorSerializer, CollectionSerializer, ProfileSerializer
from django.contrib.auth.models import User
from django.db.models.functions import Round
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from django.http import HttpResponse
from rest_framework.decorators import action
from django.db.models import Count, Avg, Min, Max
from django.db.models.functions import ExtractYear
from openpyxl import Workbook
import pyotp
from films.permissions import TotpRequires
from datetime import datetime
from django.http import HttpResponse, FileResponse
import io


class FilmsViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Film.objects.all()
    serializer_class = FilmSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    qs = qs.filter(user_id=user_id)
        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)

        rating_min = self.request.query_params.get('rating_min')
        if rating_min:
            qs = qs.filter(rating__gte=rating_min)

        rating_max = self.request.query_params.get('rating_max')
        if rating_max:
            qs = qs.filter(rating__lte=rating_max)

        genre = self.request.query_params.get('genre')
        if genre:
            qs = qs.filter(genre_id=genre)

        director = self.request.query_params.get('director')
        if director:
            qs = qs.filter(directors__id=director)

        actor = self.request.query_params.get('actor')
        if actor:
            qs = qs.filter(actors__id=actor)
        return qs.distinct()

    def create(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})

    @action(detail=True, methods=['get'], url_path='watch')
    def watch(self, request, *args, **kwargs):
        film = self.get_object()
        purchases = Purchase.objects.filter(user=request.user)
        is_purchased = False

        for purchase in purchases:
            if film in purchase.collection.films.all():
                is_purchased = True
                break

        video_field = film.video

        if video_field and is_purchased:
            buffer = io.BytesIO(video_field.read())
            buffer.seek(0)
            return FileResponse(buffer, as_attachment=False, filename='video.mp4')
        else:
            return Response({"status": "Не куплен"})

    @action(detail=True, methods=['post'], url_path='upload-video')
    def upload_video(self, request, *args, **kwargs):
        film = self.get_object()
        
        if request.user.is_superuser:
            video_file = request.FILES['video']
            film.video = video_file
            film.save()
            
            return Response({
                "status": "ok",
            })
        return Response({"status": "forbidden"})


    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()
        

    @action(detail=False, url_path='exel', methods=['GET'])
    def get_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        films = self.get_queryset()

        for film in films:
            directors = ', '.join([director.name for director in film.directors.all()])
            actors = ', '.join([actor.name for actor in film.actors.all()])
            ws.append([film.name, film.description, film.rating, film.genre.name, directors, actors])

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = FileResponse(
            buffer,
            as_attachment=True,
            filename=f"Выгрузка.xlsx"
        )
        return response


    @action(detail=False, url_path='stats', methods=['GET'])
    def get_stats(self, *args, **kwargs):
        stats = Film.objects.aggregate(
            count=Count('id'),
            avg=Round(Avg('rating'), 2),
            max=Max('rating'),
            min=Min('rating'),
        )

        serealizer = self.StatsSerializer(instance=stats)
        return Response(data=serealizer.data)

    @action(detail=True, methods=['get'], url_path='is-purchased')
    def id_purchased(self, request, pk=None):
        film = self.get_object()

        purchased = False

        if request.user.is_authenticated:
            film = Purchase.objects.filter(
                user=request.user,
                collection__films=film
            )
            if film.count() != 0:
                purchased = True

        return Response({'purchased': purchased})

class GenresViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


    def get_queryset(self):
        qs = super().get_queryset()
        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    return qs.filter(user_id=user_id)
        return qs

    def create(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})
        
    
    class StatsSerializer(serializers.Serializer):
            count = serializers.IntegerField()
            
    
    @action(detail=False, url_path='stats', methods=['GET'])
    def get_stats(self, *args, **kwargs):
        stats = Genre.objects.aggregate(
            count=Count('id'),
        )

        serealizer = self.StatsSerializer(instance=stats)
        return Response(data=serealizer.data)

class ActorsViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializer


    def get_queryset(self):
        qs = super().get_queryset()
        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    return qs.filter(user_id=user_id)
        return qs


    def create(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})
        



    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, url_path='stats', methods=['GET'])
    def get_stats(self, *args, **kwargs):
        stats = Actor.objects.aggregate(
            count=Count('id'),
            avg=Round(Avg(ExtractYear('birth_date')), 2),
            max=Max(ExtractYear('birth_date')),
            min=Min(ExtractYear('birth_date')),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(data=serializer.data)

class DirectorsViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Director.objects.all()
    serializer_class = DirectorSerializer


    def get_queryset(self):
        qs = super().get_queryset()
        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    return qs.filter(user_id=user_id)
        return qs


    def create(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, url_path='stats', methods=['GET'])
    def get_stats(self, *args, **kwargs):
        stats = Director.objects.aggregate(
            count=Count('id'),
            avg=Round(Avg(ExtractYear('birth_date'))),
            max=Max(ExtractYear('birth_date')),
            min=Min(ExtractYear('birth_date')),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(data=serializer.data)

class ReviewsViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer


    def get_queryset(self):
        qs = super().get_queryset()
        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    return qs.filter(user_id=user_id)
        return qs

    def create(self, request, *args, **kwargs):
        if self.request.user.is_authenticated and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})

    
    def update(self, request, *args, **kwargs):
        review = self.get_object()
        if self.request.user.is_authenticated and TotpRequires().has_permission(self.request, self):
            if review.user == self.request.user or self.request.user.is_superuser:
                return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        review = self.get_object()
        if self.request.user.is_authenticated and TotpRequires().has_permission(self.request, self):
            if review.user == self.request.user or self.request.user.is_superuser:
                return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        review = self.get_object()
        if self.request.user.is_authenticated and TotpRequires().has_permission(self.request, self):
            if review.user == self.request.user or self.request.user.is_superuser:
                return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})

    
    

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, url_path='stats', methods=['GET'])
    def get_stats(self, *args, **kwargs):
        stats = Review.objects.aggregate(
            count=Count('id'),
            avg=Round(Avg('rate'), 2),
            max=Max('rate'),
            min=Min('rate'),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(data=serializer.data)

    
class CollectionsViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer


    def get_queryset(self):
        qs = super().get_queryset()

        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    qs = qs.filter(user_id=user_id)
        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)

        price_min = self.request.query_params.get('price_min')
        if price_min:
            qs = qs.filter(price__gte=price_min)

        price_max = self.request.query_params.get('price_max')
        if price_max:
            qs = qs.filter(price__lte=price_max)
        return qs.distinct()

    def create(self, request, *args, **kwargs):
            if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
                return super().create(request, *args, **kwargs)
            return Response({"status": "fail"})
            
    
    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.FloatField()
        min = serializers.FloatField()

    @action(detail=False, url_path='stats', methods=['GET'])    
    def get_stats(self, *args, **kwargs):
        stats = Collection.objects.aggregate(
            count=Count('id'),
            avg=Round(Avg('price'), 2),
            max=Max('price'),
            min=Min('price'),
        )

        serializer = self.StatsSerializer(instance=stats)
        return Response(data=serializer.data)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class UsersViewset(mixins.ListModelMixin,
                GenericViewSet):
    queryset = User.objects.all().filter().select_related('profile')
    serializer_class = UserSerializer

class ProfileViewSet(mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

    @action(detail=False, url_path='refresh-totp', methods=['POST'])
    def refresh_totp(self, *args, **kwargs): 
        random_str = pyotp.random_base32()
        k = pyotp.TOTP(random_str)
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()


        url = k.provisioning_uri(name=self.request.user.username, issuer_name="FilmsViewer")
        return Response(data={
            "url": url
        })

    @action(detail=False, url_path='validate-totp', methods=['POST'])
    def validate_totp(self, request,*args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            self.request.session['totp_activated'] = True
            self.request.session['totp_timeout'] = datetime.now().timestamp() + 300
            return Response(data={"status": "ok"})
        self.request.session['totp_activated'] = False
        return Response(data={"status": "restricted"})


    @action(detail=False, url_path='me', methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }
        if self.request.user.is_authenticated:
            data.update({
                "user_name": self.request.user.username,
                "id": self.request.user.id,
                "is_superuser": self.request.user.is_superuser,
            })
        return Response(data=data)

    @action(detail=False, url_path='logout', methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()


    @action(detail=False, url_path='login', methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({'success': success, 'status': status_code})


class FilmsImagesViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = FilmImages.objects.all()
    serializer_class = FilmImagesSerializer

    def create(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": 'fail'})
    
    def update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if self.request.user.is_superuser and TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

class PurchasesViewset(
                mixins.ListModelMixin,
                mixins.CreateModelMixin,
                mixins.UpdateModelMixin,
                mixins.RetrieveModelMixin,
                mixins.DestroyModelMixin,
                GenericViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer

    def perform_create(self, serializer):
        if (self.request.user.is_authenticated):
            if (TotpRequires().has_permission(self.request, self)):
                serializer.save(user=self.request.user)


    def get_queryset(self):
        qs = super().get_queryset()
        if (self.request.user.is_authenticated):
            if self.request.user.is_superuser:
                user_id = self.request.query_params.get('userId')
                if user_id:
                    return qs.filter(user_id=user_id)
                else:
                    return qs.filter(user=self.request.user)
            else:
                return qs.filter(user=self.request.user)
        
            
    def create(self, request, *args, **kwargs):
        if TotpRequires().has_permission(self.request, self):
            return super().create(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def update(self, request, *args, **kwargs):
        if TotpRequires().has_permission(self.request, self):
            return super().update(request, *args, **kwargs)
        return Response({"status": "fail"})
        

    def destroy(self, request, *args, **kwargs):
        if TotpRequires().has_permission(self.request, self):
            return super().destroy(request, *args, **kwargs)
        return Response({"status": "fail"})
        
        
    def partial_update(self, request, *args, **kwargs):
        if TotpRequires().has_permission(self.request, self):
            return super().partial_update(request, *args, **kwargs)
        return Response({"status": "fail"})
        
