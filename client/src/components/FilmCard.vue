<script setup>
import { onBeforeMount } from 'vue';


const props = defineProps({
    filmsList: Array,
    onRemoveFilm: Function,
    onFilmEditClick: Function,
    isSuperuser: Boolean,
});



</script>
<template>
    <div v-for="film in filmsList" :key="film.id" class="container">
        <div class="show-block">
            <router-link :to="`/films/${film.id}`">{{ film.name }}</router-link>
            <div v-show="film.picture" data-bs-toggle="modal" data-bs-target="#showPictureModal" @click="showPictureModalChange(film.picture)">
                <img :src="film.picture" style="max-height: 60px;">
            </div>
            <button v-if="is_superuser" class="btn btn-success" @click="onFilmEditClick(film)" data-bs-toggle="modal" data-bs-target="#editFilmModal">
                <i class="bi bi-pen-fill"></i>
            </button>
            
            <button v-if="is_superuser" class="btn btn-danger" @click="onRemoveFilm(film)">
                <i class="bi bi-x"></i>
            </button>
        </div>
    </div>
</template>
<style>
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