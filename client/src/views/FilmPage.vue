<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import Cookies from 'js-cookie';
import axios from "axios";
import { useRoute } from 'vue-router';

const film = ref();
const route = useRoute();
const actors = ref([]);
const directors = ref([]);
const loading = ref(false);
const showPictureModal = ref();


async function fetchFilmData() {
    const r = await axios.get(`/api/films/${route.params.id}`);
    film.value = r.data;
}

async function onLoadClick() {
    await fetchFilmData();
    await fetchDirectors();
    await fetchActors();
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
    onLoadClick();
});

async function showPictureModalChange(picture) {
    showPictureModal.value = picture
}

</script>
<template>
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
    <div v-if="film" class="container">
        <div v-if="loading">Загрузка...</div>
        <div v-else-if="film">
            <h1>{{ film.name }}</h1>
            <p>{{ film.description }}</p>
            <p>Рейтинг: {{ film.rating }}</p>
        </div>
        <div v-show="film.picture" data-bs-toggle="modal" data-bs-target="#showPictureModal" @click="showPictureModalChange(film.picture)">
            <img :src="film.picture" style="max-height: 60px;">
        </div>
        <div style="width: 500px;">
            <div :id="`carouselExample${film.id}`" class="carousel slide">
                <div class="carousel-inner">
                    <div class="carousel-item active">
                        <img class="d-block w-100" :src="film.images?.[0]?.image" :key="film.images?.[0]?.id">
                    </div>
                    
                    <div data-bs-toggle="modal"  class="carousel-item" v-for="img in film.images.slice(1)" :key="img.id">
                        <img class="d-block w-100" :src="img.image">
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
        <h3>Режиссёры:</h3>
        <ul>
            <li v-for="director in filmDirectors" :key="director.id">
                {{ director.name }}
            </li>
        </ul>

        <h3>Актёры:</h3>
        <ul>
            <li v-for="actor in filmActors" :key="actor.id">
                {{ actor.name }}
            </li>
        </ul>
    </div>
</template>
<style>

</style>