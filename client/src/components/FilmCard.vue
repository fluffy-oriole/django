<script setup>

const props = defineProps({
    filmsList: Array,
});


</script>
<template>
    <div class="container">
        <div class="show-block">
            <router-link v-for="film in filmsList" :key="film.id" class="container" :to="`/films/${film.id}`">
                <div class="show-block">
                    {{ film.name }}
                    <div v-show="film.picture" data-bs-toggle="modal" data-bs-target="#showPictureModal" @click="showPictureModalChange(film.picture)">
                        <img :src="film.picture" style="max-height: 60px;">
                    </div>
                    <button class="btn btn-success" @click="onFilmEditClick(film)" data-bs-toggle="modal" data-bs-target="#editFilmModal">
                        <i class="bi bi-pen-fill"></i>
                    </button>
                    
                    <button class="btn btn-danger" @click="onRemoveFilm(film)">
                        <i class="bi bi-x"></i>
                    </button>
                </div>
            </router-link>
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