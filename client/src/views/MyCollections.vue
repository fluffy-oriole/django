<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

const films = ref([]);
const purchases = ref([]);
const loading = ref(false);
const collections = ref([]);
const userIdTofilter = ref(null);
const users = ref([]);

async function fetchUsers() {
    loading.value = true;
    const r = await axios.get('/api/users/');
    users.value = r.data;
    loading.value = false;
}

async function fetchPurchases() {
    loading.value = true;
    const r = await axios.get('/api/purchase/');
    purchases.value = r.data;
    loading.value = false;
}

async function fetchFilms() {
    const r = await axios.get('/api/films/');
    films.value = r.data;
}

async function fetchCollections() {
    loading.value = true;
    const r = await axios.get('/api/collections/');
    collections.value = r.data;
    loading.value = false;
}

function isPurchased(collection) {
    for (let purchase of purchases.value) {
        if (purchase.collection === collection.id) {
            return true;
        }
    }
    return false;
}

const purchasedCollections = computed(() => {
    return collections.value.filter(collection => isPurchased(collection));
});

onBeforeMount(() => {
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    onLoadClick();
});

async function onLoadClick() {
    await fetchPurchases();
    await fetchCollections();
    await fetchUsers();
    await fetchFilms();
}

</script>
<template>
    <div class="container mt-3">
        <div v-if="is_superuser" class="row">
            <select class="form-select" v-model="userIdTofilter" @change="onFilterChange">
                <option :value="null">Все пользователи</option>
                <option :value="user.id" v-for="user in users">{{ user.username }}</option>
            </select>
        </div>

        <div v-if="purchasedCollections==0" class="mt-3">Покупок еще нет :(</div>

        <div v-for="collection in purchasedCollections" :key="collection.id" class="show-block mt-3">
            <div>
                <router-link :to="`/collections/${collection.id}`">{{ collection.name }}</router-link>
                <div>Цена: {{ collection.price }}</div>

                <div v-if="collection.films">
                    Фильмы:
                    <span v-if="Array.isArray(collection.films)">
                        {{ collection.films.map(film => typeof film === 'object' ? film.name : films.find(f => f.id === film)?.name ?? film).join(', ') }}
                    </span>
                </div>
            </div>

            <button
                class="btn btn-success"
                data-bs-toggle="modal"
                data-bs-target="#editCollectionModal"
                @click="onCollectionEditClick(collection)"
            >
                <i class="bi bi-pencil"></i>
            </button>

            <button
                class="btn btn-danger"
                @click="onRemoveCollection(collection)"
            >
                <i class="bi bi-x"></i>
            </button>
        </div>
    </div>
</template>
<style scoped>
.show-block {
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 20fr 1fr 1fr 1fr;
    align-content: center;
    align-items: center;
    gap: 16px;
}
</style>