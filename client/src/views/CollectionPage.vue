<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import Cookies from 'js-cookie';
import axios from "axios";
import { useRoute } from 'vue-router';
import FilmCard from '@/components/FilmCard.vue';

const loading = ref(false);
const route = useRoute();
const collectionId = route.params.id;
const collection = ref(null);

const films = ref([]);

async function fetchFilms() {
    loading.value = true;
    const r = await axios.get('/api/films/');
    films.value = r.data;
    loading.value = false;
    console.log('Fetched films:', films.value);
}

async function fetchCollection() {
    loading.value = true;
    const r = await axios.get(`/api/collections/${collectionId}/`);
    loading.value = false;
    collection.value = r.data;
}



onBeforeMount(() => {
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    onLoadClick();
});

async function onLoadClick() {
    await fetchFilms();
    await fetchCollection();
}

const collectionFilms = computed(() => {
    return films.value.filter(film => collection.value.films.includes(film.id));
});


</script>
<template>
    <div v-if="loading">
        <span>Loading...</span>
    </div>
    <FilmCard :filmsList="collectionFilms" />
</template>
<style>

</style>