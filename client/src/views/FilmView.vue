<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import Cookies from 'js-cookie';
import axios from "axios";
import FilmCard from '@/components/FilmCard.vue';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';


const profileStore = useProfileStore();
const {
    is_superuser,

} = storeToRefs(profileStore)

const loading = ref(false);

const films = ref([]);
const filmToAdd = ref({ directors: [], actors: [] });
const filmToEdit = ref({ directors: [], actors: [] })

const genres = ref([]);
const actors = ref([]);
const directors = ref([]);

const filmPictureRef = ref();
const filmEditPictureRef = ref();

const filmAddImageUrl = ref();
const filmEditImageUrl = ref();

const showPictureModal = ref();

const filmImages = ref([]);
const filmImagesRef = ref();

const filmEditImages = ref([]);
const filmEditImagesRef = ref();

const users = ref([]);
const userIdTofilter = ref(null);

const countOfFilms = ref(0);
const avgRatingOfFilms = ref(0);
const minRatingOfFilms = ref(0);
const maxRatingOfFilms = ref(0);

const page = ref(0);
const pageItemsCount = ref(10);

const filmVideoRef = ref();
const filmVideo = ref(null);

const filmEditVideoRef = ref();
const filmEditVideo = ref(null);

const filters = ref({
    name: '',
    ratingMin: '',
    ratingMax: '',
    genre: null,
    director: null,
    actor: null,
});

function onFiltersReset() {
    filters.value = {
        name: '',
        ratingMin: '',
        ratingMax: '',
        genre: null,
        director: null,
        actor: null,
    };
    fetchFilms();
}

let filterTimer = null;
function onFiltersChange() {
    clearTimeout(filterTimer);
    filterTimer = setTimeout(fetchFilms, 300);
}


const filteredFilms = computed(() => {
    return films.value.slice(
        page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
     );
})

const pagesCount = computed(() => {
    return Math.trunc(films.value.length / pageItemsCount.value + 1);
})

async function fetchFilmStats() {
    loading.value = true;
    const r = await axios.get('/api/films/stats/');
    console.log(r.data);
    countOfFilms.value = r.data.count;
    avgRatingOfFilms.value = r.data.avg;
    maxRatingOfFilms.value = r.data.max;
    minRatingOfFilms.value = r.data.min;
    console.log(countOfFilms.value, avgRatingOfFilms.value, minRatingOfFilms.value, maxRatingOfFilms.value);
    loading.value = false;
}

async function fetchUsers() {
    loading.value = true;
    const r = await axios.get('/api/users/');
    users.value = r.data;
    loading.value = false;
}

async function fetchDirectors() {
    loading.value = true;
    const r = await axios.get('/api/directors/');
    directors.value = r.data;
    loading.value = false;
}

async function fetchActors() {
    loading.value = true;
    const r = await axios.get('/api/actors/');
    actors.value = r.data;  
    loading.value = false;
}

async function fetchGenres() {
    loading.value = true;
    const r = await axios.get('/api/genres/');
    genres.value = r.data;
    loading.value = false;
}

async function fetchFilms() {
    loading.value = true;

    const params = { userId: userIdTofilter.value };
    if (filters.value.name) {
        params.name = filters.value.name;
    }
    if (filters.value.ratingMin !== '') {
        params.rating_min = filters.value.ratingMin;
    }
    if (filters.value.ratingMax !== '') {
        params.rating_max = filters.value.ratingMax;
    }
    if (filters.value.genre) {
        params.genre = filters.value.genre;
    }
    if (filters.value.director) {
        params.director = filters.value.director;
    }
    if (filters.value.actor) {
        params.actor = filters.value.actor;
    }

    const r = await axios.get('/api/films/', { params });
    films.value = r.data;
    loading.value = false;
}


async function onLoadClick() {
    await fetchFilms();
    await fetchGenres();
    await fetchActors();
    await fetchDirectors();
    await fetchUsers();
    await fetchFilmStats();
}


onBeforeMount(async () => {
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
    await onLoadClick();
});


async function onFilmAdd() {
    const formData = new FormData();
    formData.append('picture', filmPictureRef.value.files[0]);

    formData.set('name', filmToAdd.value.name);
    formData.set('description', filmToAdd.value.description);
    formData.set('rating', filmToAdd.value.rating);
    formData.set('genre', filmToAdd.value.genre);

    for (const d of filmToAdd.value.directors) {
        formData.append('directors', d);
    }

    for (const a of filmToAdd.value.actors) {
        formData.append('actors', a);
    }

    const film = await axios.post('/api/films/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    });

    for (const file of filmImages.value) {
        const imageFormData = new FormData();
        imageFormData.append('film', film.data.id);
        imageFormData.append('image', file);

        await axios.post('/api/film-images/', imageFormData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
    }

    const filmId = film.data.id;

    const videoFormData = new FormData();
    videoFormData.append('video', filmVideo.value);
    const r = await axios.post(
        `/api/films/${filmId}/upload-video/`, 
        videoFormData
    );


    await fetchFilms();
}


async function onRemoveFilm(film) {
    await axios.delete(`/api/films/${film.id}/`);
    await fetchFilms();
}


async function onFilmEditClick(film) {
    filmToEdit.value = { ...film };
    filmEditImageUrl.value = film.picture;
}


async function onUpdateFilm() {
    const formData = new FormData();

    formData.set('name', filmToEdit.value.name);
    formData.set('description', filmToEdit.value.description);
    formData.set('rating', filmToEdit.value.rating);
    formData.set('genre', filmToEdit.value.genre);

    for (const d of filmToEdit.value.directors) {
        formData.append('directors', d);
    }

    for (const a of filmToEdit.value.actors) {
        formData.append('actors', a);
    }

    const newPicture = filmEditPictureRef.value?.files?.[0];
    if (newPicture) {
        formData.append('picture', newPicture);
    }

    await axios.put(`/api/films/${filmToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    });

    const videoFormData = new FormData();
    videoFormData.append('video', filmEditVideo.value);

    const videoResponse = await axios.post(
        `/api/films/${filmToEdit.value.id}/upload-video/`,
        videoFormData
    );

    if (filmEditImages.value.length) {
        for (const img of filmToEdit.value.images) {
            await axios.delete(`/api/film-images/${img.id}/`);
        }

        for (const file of filmEditImages.value) {
            const imageFormData = new FormData();
            imageFormData.append('film', filmToEdit.value.id);
            imageFormData.append('image', file);

            await axios.post('/api/film-images/', imageFormData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
        }
    }
    await fetchFilms();
}

async function filmsAddPictureChange() {
    filmAddImageUrl.value = URL.createObjectURL(filmPictureRef.value.files[0]);
}

async function filmEditPictureChange() {
    const file = filmEditPictureRef.value?.files?.[0];
    if (file) {
        filmEditImageUrl.value = URL.createObjectURL(file);
    }
}

async function filmEditImagesChange() {
    filmEditImages.value = Array.from(filmEditImagesRef.value.files);
}

async function showPictureModalChange(picture) {
    showPictureModal.value = picture
}

async function filmImagesChange() {
    filmImages.value = Array.from(filmImagesRef.value.files);
}

async function onFilterChange() {
    fetchFilms()
}

async function filmVideoChange() {
    const file = filmVideoRef.value?.files?.[0];
    filmVideo.value = file;
}

async function addVideo() {
    await axios.post('/api/film-images/', imageFormData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    });
}

async function onFilmsGenerateExel() {
    const r = await axios.get('/api/films/exel/', {
        responseType: 'blob'
    });

    const url = window.URL.createObjectURL(new Blob([r.data]));
    const link = document.createElement('a');

    link.href = url;
    link.setAttribute('download', 'films.xlsx');

    document.body.appendChild(link);
    link.click();

    link.remove();
    window.URL.revokeObjectURL(url);
}


async function filmEditVideoChange() {
    const file = filmEditVideoRef.value?.files?.[0];
    if (file) {
        filmEditVideo.value = file;
    }
}

</script>
<template>
    <div class="modal fade" id="editFilmModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h1 class="modal-title fs-5" id="exampleModalLabel">
                        Редактировать фильм
                    </h1>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <div class="col">
                            <div class="form-floating">
                                <input
                                    type="text"
                                    class="form-control"
                                    v-model="filmToEdit.name"
                                />
                                <label for="floatingInput">Название</label>
                            </div>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="filmToEdit.genre">
                                    <option :value="g.id" v-for="g in genres" :key="g.id">
                                        {{ g.name }}
                                    </option>
                                </select>
                                <label for="floatingInput">Жанр</label>
                            </div>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <textarea
                                    class="form-control"
                                    v-model="filmToEdit.description"
                                ></textarea>
                                <label for="floatingInput">Описание</label>
                            </div>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <input
                                    type="number"
                                    class="form-control"
                                    v-model.number="filmToEdit.rating"
                                />
                                <label for="floatingInput">Рейтинг</label>
                            </div>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="filmToEdit.directors" multiple>
                                    <option :value="director.id" v-for="director in directors" :key="director.id">
                                        {{ director.name }}
                                    </option>
                                </select>
                                <label for="floatingInput">Режиссёры</label>
                            </div>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col">
                            <div class="form-floating">
                                <select class="form-select" v-model="filmToEdit.actors" multiple>
                                    <option :value="actor.id" v-for="actor in actors" :key="actor.id">
                                        {{ actor.name }}
                                    </option>
                                </select>
                                <label for="floatingInput">Актёры</label>
                            </div>
                        </div>
                    </div>
                    <div class="row" mt-3>
                        <div class="col-auto">
                            <input type="file" class="form-control" ref="filmEditPictureRef" @change="filmEditPictureChange"/>
                        </div>

                        <div class="col-auto">
                            <label>Обложка из фильма (необязательно)</label>
                            <img :src="filmEditImageUrl" style="max-height: 60px;" alt="">
                        </div>
                    </div>
                    <div class="row">
                        <label>Кадры из фильма (необязательно)</label>
                        <div class="col-auto">
                            <input type="file" class="form-control" ref="filmEditImagesRef" @change="filmEditImagesChange" multiple/>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col-auto">
                            <label>Новое видео (необязательно)</label>
                            <input 
                                type="file" 
                                class="form-control" 
                                ref="filmEditVideoRef" 
                                @change="filmEditVideoChange"
                                accept="video/*"
                            />
                        </div>
                        <div class="col-auto" v-if="filmToEdit.video">
                            <video :src="filmToEdit.video" controls style="max-height: 100px;"></video>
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
                        @click="onUpdateFilm"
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
                <img :src="showPictureModal" style="max-height: 700px; max-width: 900px;">
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            </div>
            </div>
        </div>
    </div>


    <div class="container">
        <div v-if="loading">Загрузка...</div>

        <div v-if="is_superuser" class="card mb-4 mt-4">
            <div class="card-body">
                <h5 class="card-title mb-3">Добавить фильм</h5>

                <form @submit.prevent.stop="onFilmAdd">
                    <div class="row g-3 mb-3">
                        <div class="col-md-4">
                            <label class="form-label">Название</label>
                            <input
                                type="text"
                                class="form-control"
                                v-model="filmToAdd.name"
                                required
                            />
                        </div>
                        <div class="col-md-5">
                            <label class="form-label">Описание</label>
                            <input
                                type="text"
                                class="form-control"
                                v-model="filmToAdd.description"
                                required
                            />
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">Рейтинг</label>
                            <input
                                type="number"
                                class="form-control"
                                v-model="filmToAdd.rating"
                                required
                            />
                        </div>
                    </div>

                    <div class="row g-3 mb-3">
                        <div class="col-md-4">
                            <label class="form-label">Жанр</label>
                            <select class="form-select" v-model="filmToAdd.genre" required>
                                <option
                                    v-for="genre in genres"
                                    :key="genre.id"
                                    :value="genre.id"
                                >
                                    {{ genre.name }}
                                </option>
                            </select>
                        </div>
                        <div class="col-md-4">
                            <label class="form-label">Режиссёры</label>
                            <select
                                class="form-select"
                                v-model="filmToAdd.directors"
                                multiple
                                required
                            >
                                <option
                                    v-for="director in directors"
                                    :key="director.id"
                                    :value="director.id"
                                >
                                    {{ director.name }}
                                </option>
                            </select>
                        </div>
                        <div class="col-md-4">
                            <label class="form-label">Актёры</label>
                            <select
                                class="form-select"
                                v-model="filmToAdd.actors"
                                multiple
                                required
                            >
                                <option
                                    v-for="actor in actors"
                                    :key="actor.id"
                                    :value="actor.id"
                                >
                                    {{ actor.name }}
                                </option>
                            </select>
                        </div>
                    </div>

                    <div class="row g-3 align-items-end mb-3">
                        <div class="col-md-3">
                            <label class="form-label">Обложка</label>
                            <input
                                type="file"
                                class="form-control"
                                ref="filmPictureRef"
                                @change="filmsAddPictureChange"
                            />
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">Кадры из фильма</label>
                            <input
                                type="file"
                                class="form-control"
                                ref="filmImagesRef"
                                @change="filmImagesChange"
                                multiple
                            />
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">Видео</label>
                            <input
                                type="file"
                                class="form-control"
                                ref="filmVideoRef"
                                @change="filmVideoChange"
                                accept="video/*"
                            />
                        </div>
                        <div class="col-md-3">
                            <img
                                v-if="filmAddImageUrl"
                                :src="filmAddImageUrl"
                                class="img-thumbnail"
                                style="max-height: 60px;"
                                alt=""
                            />
                        </div>
                    </div>

                    <div class="d-flex justify-content-end">
                        <button type="submit" class="btn btn-primary">
                            Добавить
                        </button>
                    </div>
                </form>
            </div>
        </div>
        <div>
            <div><strong>Статистика</strong></div>
            <div>Количество фильмов: {{ countOfFilms }}</div>
            <div>Средний рейтинг: {{ avgRatingOfFilms }}</div>
            <div>Максимальный рейтинг: {{ maxRatingOfFilms }}</div>
            <div>Минимальный рейтинг: {{ minRatingOfFilms }}</div>
        </div>

        <div class="card mb-3 mt-4">
            <div class="card-body">
                <h5 class="card-title mb-3">Фильтры</h5>

                <div class="row g-2 mb-2">
                    <div class="col-md-4">
                        <label class="form-label">Название</label>
                        <input
                            type="text"
                            class="form-control"
                            v-model="filters.name"
                            @input="onFiltersChange"
                            placeholder="Поиск по названию"
                        />
                    </div>

                    <div class="col-md-4">
                        <label class="form-label">Жанр</label>
                        <select
                            class="form-select"
                            v-model="filters.genre"
                            @change="onFiltersChange"
                        >
                            <option :value="null">Все жанры</option>
                            <option
                                v-for="g in genres"
                                :key="g.id"
                                :value="g.id"
                            >
                                {{ g.name }}
                            </option>
                        </select>
                    </div>

                    <div class="col-md-2">
                        <label class="form-label">Рейтинг от</label>
                        <input
                            type="number"
                            class="form-control"
                            v-model="filters.ratingMin"
                            @input="onFiltersChange"
                        />
                    </div>

                    <div class="col-md-2">
                        <label class="form-label">Рейтинг до</label>
                        <input
                            type="number"
                            class="form-control"
                            v-model="filters.ratingMax"
                            @input="onFiltersChange"
                        />
                    </div>
                </div>

                <div class="row g-2">
                    <div class="col-md-5">
                        <label class="form-label">Режиссёр</label>
                        <select
                            class="form-select"
                            v-model="filters.director"
                            @change="onFiltersChange"
                        >
                            <option :value="null">Все режиссёры</option>
                            <option
                                v-for="d in directors"
                                :key="d.id"
                                :value="d.id"
                            >
                                {{ d.name }}
                            </option>
                        </select>
                    </div>

                    <div class="col-md-5">
                        <label class="form-label">Актёр</label>
                        <select
                            class="form-select"
                            v-model="filters.actor"
                            @change="onFiltersChange"
                        >
                            <option :value="null">Все актёры</option>
                            <option
                                v-for="a in actors"
                                :key="a.id"
                                :value="a.id"
                            >
                                {{ a.name }}
                            </option>
                        </select>
                    </div>

                    <div class="col-md-2 d-flex align-items-end">
                        <button
                            type="button"
                            class="btn btn-outline-secondary w-100"
                            @click="onFiltersReset"
                        >
                            Сбросить
                        </button>
                    </div>
                </div>
            </div>
        </div>
        
        <strong><div class="mb-3">Фильмы</div></strong>
        <button class="btn btn-dark mb-3" @click="onFilmsGenerateExel()" >Сохранить фильмы в exel</button>
        <div v-if="is_superuser" class="row">
            <select class="form-select" v-model="userIdTofilter" @change="onFilterChange">
                <option :value="null">Все пользователи</option>
                <option :value="user.id" v-for="user in users">{{ user.username }}</option>
            </select>
        </div>

        <FilmCard :films-list="filteredFilms" :on-remove-film="onRemoveFilm" :on-film-edit-click="onFilmEditClick" :is-superuser="is_superuser"/>
        
    
        <nav aria-label="Page navigation example">
            <ul class="pagination justify-content-center">
                <div v-if="page - 1 > 0">
                    <li class="page-item">
                        <a @click="page = page -1" class="page-link">Previous</a>
                    </li>
                </div>
                <li @click="page = page - 1" class="page-item" v-if="page - 1 > 0"><a class="page-link" >{{ page - 1 }}</a></li>
                <li class="page-item" v-if="page > 0"><a class="page-link" >{{ page }}</a></li>
                <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link" >{{ page + 1 }}</a></li>
                <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link" >{{ page + 2 }}</a></li>
                <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link" >{{ page + 3 }}</a></li>

                <div v-if="page < pagesCount">
                    <li class="page-item">
                        <a @click="page = page + 1" class="page-link" href="#">Next</a>
                    </li>
                </div>
            </ul>
        </nav>
    </div>
</template>

<style scoped>
.show-block {
    display: grid;
    grid-template-columns: 1fr auto auto auto;
    align-items: center;
    gap: 16px;
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid;
    border-radius: 8px;
}
</style>
