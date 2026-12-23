<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import Cookies from 'js-cookie';
import axios from "axios";
import { useRoute } from 'vue-router';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';


const profileStore = useProfileStore();
const {
    is_superuser,
    id,
    is_authenticated

} = storeToRefs(profileStore)


const film = ref();
const films = ref([]);
const route = useRoute();
const actors = ref([]);
const directors = ref([]);
const loading = ref(false);
const showPictureModal = ref();
const reviews = ref([]);
const userIdTofilter = ref(null);
const reviewToAdd = ref({});
const reviewToEdit = ref({})
const countOfReviews = ref(0);
const avgRateOfReviews = ref(0);
const maxRateOfReviews = ref(0);
const minRateOfReviews = ref(0);
const users = ref([]);
const isPurchased = ref(false);

async function fetchFilms() {
    const r = await axios.get('/api/films/');
    films.value = r.data;
}

async function fetchFilmData() {
    const r = await axios.get(`/api/films/${route.params.id}/`);
    film.value = r.data;
}

async function checkIsPurchased() {
    const r = await axios.get(`/api/films/${route.params.id}/is-purchased/`);
    isPurchased.value = r.data.purchased;
}

async function onLoadClick() {
    await fetchFilmData();
    await fetchDirectors();
    await fetchActors();
    await fetchReviews();
    await fetchStats();
    await fetchUsers();
    await fetchFilms();
    await checkIsPurchased();
    await loadVideo();
}

async function fetchDirectors() {
    loading.value = true;
    const r = await axios.get('/api/directors/');
    directors.value = r.data;
    loading.value = false;
}

async function fetchUsers() {
    loading.value = true;
    const r = await axios.get('/api/users/');
    users.value = r.data;
    loading.value = false;
}

async function fetchActors() {
    loading.value = true;
    const r = await axios.get('/api/actors/');
    actors.value = r.data;  
    loading.value = false;
}

const filmDirectors = computed(() => {
    return directors.value.filter(director =>
        film.value?.directors.includes(director.id)
    );
});

const filmActors = computed(() => {
    return actors.value.filter(actor =>
        film.value?.actors.includes(actor.id)
    );
});

onBeforeMount(async () => {
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
    await onLoadClick();
});

async function showPictureModalChange(picture) {
    showPictureModal.value = picture
}

async function fetchReviews() {
    loading.value = true;
    const r = await axios.get('/api/reviews/', { params: { userId: userIdTofilter.value } });
    reviews.value = r.data;
    loading.value = false;
}

const filteredReviews = computed(() => {
    return reviews.value.filter(review =>
        review.film === film.value?.id
    );
})


async function onReviewEditClick(review) {
    reviewToEdit.value = { ...review };
}

async function onUpdateReview() {
    reviewToEdit.value.film = route.params.id;
    reviewToEdit.value.author = id;
    await axios.put(`/api/reviews/${reviewToEdit.value.id}/`, {
    ...reviewToEdit.value,
    });
    await fetchReviews();
    await fetchStats();
}

async function onRemoveReview(review) {
    await axios.delete(`/api/reviews/${review.id}/`);
    await fetchReviews();
    await fetchStats();
}


async function onReviewAdd() {
    reviewToAdd.value.film = route.params.id;
    reviewToAdd.value.author = profileStore.id;
    await axios.post('/api/reviews/', {
        ...reviewToAdd.value,
    });

    reviewToAdd.value = {};
    await fetchReviews();
    await fetchStats();
}

async function fetchStats() {
    const r = await axios.get('/api/reviews/stats');
    countOfReviews.value = r.data.count;
    avgRateOfReviews.value = r.data.avg;
    maxRateOfReviews.value = r.data.max;
    minRateOfReviews.value = r.data.min;
}

const videoURL = ref(null);

async function loadVideo() {
    if (!isPurchased.value) {
        videoURL.value = null;
        return;
    }
    const r = await axios.get(`/api/films/${route.params.id}/watch/`, {
        responseType: 'blob'
    });

    videoURL.value = URL.createObjectURL(r.data);
}

</script>
<template>
    <div class="modal fade" id="editReviewModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5">
                        редактировать рецензию
                    </h1>
                    <button
                        type="button"
                        class="btn-close"
                        data-bs-dismiss="modal"
                        aria-label="Close"
                    ></button>
                </div>
                <div class="modal-body">
                    
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <textarea
                                    class="form-control"
                                    v-model="reviewToEdit.review_text"
                                ></textarea>
                                <label>Текст рецензии</label>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <input
                                    type="number"
                                    class="form-control"
                                    v-model.number="reviewToEdit.rate"
                                />
                                <label>Оценка</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button
                        type="button"
                        class="btn btn-secondary"
                        data-bs-dismiss="modal"
                    >
                        Закрыть
                    </button>
                    <button
                        data-bs-dismiss="modal"
                        type="button"
                        class="btn btn-primary"
                        @click="onUpdateReview"
                    >
                        Сохранить
                    </button>
                </div>
            </div>
        </div>
    </div>
    <div class="modal" tabindex="-1" id="showPictureModal">
        <div class="modal-dialog modal-xl">
            <div class="modal-content">
            <div class="modal-header">
                <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Закрыть"></button>
            </div>
            <div class="modal-body d-flex justify-content-center">
                <img :src="showPictureModal">
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            </div>
            </div>
        </div>
    </div>
    <div v-if="film" class="container film-block">
        <div v-if="loading">Загрузка...</div>
        <div class="flex-row">
            <div v-show="film.picture" data-bs-toggle="modal" data-bs-target="#showPictureModal" @click="showPictureModalChange(film.picture)">
                <img class="cover" :src="film.picture">
            </div>


            <div class="flex-row">
                <div>
                    <h1>{{ film.name }}</h1>
                    <p class="text-muted">{{ film.description }}</p>
                    <p><strong>Рейтинг:</strong> {{ film.rating }}</p>

                    <p>
                        <strong>Режиссёры: </strong>
                        <span v-for="director in filmDirectors" :key="director.id">
                            {{ director.name }}<span v-if="director !== filmDirectors[filmDirectors.length - 1]">, </span>
                        </span>
                    </p>

                    <p>
                        <strong>Актёры: </strong>
                        <span v-for="actor in filmActors" :key="actor.id">
                            {{ actor.name }}<span v-if="actor !== filmActors[filmActors.length - 1]">, </span>
                        </span>
                    </p>
                </div>
            </div>
        </div>
      
  
        <div class="carousel-images">
            <div :id="`carouselExample${film.id}`" class="carousel slide">
                <div class="carousel-inner">
                    <div class="carousel-item active">
                        <img class="d-block image-of-film" :src="film.images?.[0]?.image" :key="film.images?.[0]?.id">
                    </div>
                    
                    <div data-bs-toggle="modal"  class="carousel-item" v-for="img in film.images.slice(1)" :key="img.id">
                        <img class="d-block image-of-film" :src="img.image">
                    </div>
                </div>
                <button class="carousel-control-prev" type="button" :data-bs-target="`#carouselExample${film.id}`" data-bs-slide="prev">
                    <span class="carousel-control-prev-icon" aria-hidden="true"></span>
                    <span class="visually-hidden">Previous</span>
                </button>
                <button class="carousel-control-next" type="button" :data-bs-target="`#carouselExample${film.id}`" data-bs-slide="next">
                    <span class="carousel-control-next-icon" aria-hidden="true"></span>
                    <span class="visually-hidden">Next</span>
                </button>
            </div>
        </div>

        <div v-if="isPurchased" class="video-wrapper">
            <video :src="`${videoURL}`" controls ></video>
        </div>
        
    </div>

    <div class="container film-block" v-if="is_authenticated">
        <strong><div>Добавить рецензию</div></strong>

        <form @submit.prevent.stop="onReviewAdd">
            <div class="row">
                

                <div class="col">
                    <div class="form-floating">
                        <textarea
                            class="form-control"
                            v-model="reviewToAdd.review_text"
                            required
                        ></textarea>
                        <label>Текст рецензии</label>
                    </div>
                </div>

                <div class="col-auto">
                    <div class="form-floating">
                        <input
                            type="number"
                            class="form-control"
                            v-model.number="reviewToAdd.rate"
                            required
                        />
                        <label>Оценка</label>
                    </div>
                </div>

                <div class="col-auto">
                    <button type="submit" class="btn btn-primary">
                        Добавить
                    </button>
                </div>
            </div>
        </form>

        <div class="row">
            <select class="form-select" v-model="userIdTofilter" @change="onFilterChange">
                <option :value="null">Все пользователи</option>
                <option :value="user.id" v-for="user in users">{{ user.username }}</option>
            </select>
        </div>

        <div
            v-for="review in filteredReviews"
            :key="review.id"
            class="show-block container"
        >
            <div>
                <strong><div>Рецензии</div></strong>

        
                <strong>
                    {{ review.film }}
                </strong>
                <div>{{ review.review_text }}</div>
                <div>Автор: {{ review.author }}</div>
                <div>Оценка: {{ review.rate }}</div>
            </div>

            <button
                v-if="review.author === id || is_superuser"
                class="btn btn-success"
                @click="onReviewEditClick(review)"
                data-bs-toggle="modal"
                data-bs-target="#editReviewModal"
            >
                <i class="bi bi-pen-fill"></i>
            </button>

            <button
                v-if="review.author === id || is_superuser"
                class="btn btn-danger"
                @click="onRemoveReview(review)"
            >
                <i class="bi bi-x"></i>
            </button>
        </div>
    </div>
    
</template>
<style>
.cover {
    max-height: 500px;
}
.film-block {
    max-width: 1200px;
    padding: 70px;
    border: 1px solid black;
    border-radius: 35px;
    margin-top: 70px;
    display: flex;
    flex-direction: column;
    gap: 50px;
}

.flex-row {
    display: flex;
    gap:80px;
}

.carousel-images {
    display: flex;
    margin: 0 auto;
    justify-content: center;
    padding: 50px;
}

.image-of-film {
    max-height: 500px;
    min-height: 500px;
}
.video-wrapper {
    display: flex;
    justify-content: center;
}
</style>