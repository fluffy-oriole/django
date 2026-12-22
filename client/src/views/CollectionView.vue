<script setup>
import { ref, computed, onBeforeMount } from 'vue';
import Cookies from 'js-cookie';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const filters = ref({
    name: '',
    priceMin: '',
    priceMax: '',
});

const profileStore = useProfileStore();
const {
    is_authenticated,
    is_superuser,

} = storeToRefs(profileStore)


const collections = ref([]);
const films = ref([]);
const loading = ref(false);
const collectionToAdd = ref({ films: [] });
const collectionToEdit = ref({ films: [] });

const purchases = ref([]);

const users = ref([]);
const userIdTofilter = ref(null);

const countOfCollections = ref(0);
const avgPriceOfCollections = ref(0);
const maxPriceOfCollections = ref(0);
const minPriceOfCollections = ref(0);

const page = ref(0);
const pageItemsCount = ref(10);

const filteredCollections = computed(() => {
    return collections.value.slice(
        page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
     );
})

const pagesCount = computed(() => {
    return Math.trunc(collections.value.length / pageItemsCount.value + 1);
})

async function fetchCollections() {
    loading.value = true;

    const params = { userId: userIdTofilter.value };
    if (filters.value.name) {
        params.name = filters.value.name;
    }
    if (filters.value.priceMin !== '') {
        params.price_min = filters.value.priceMin;
    }
    if (filters.value.priceMax !== '') {
        params.price_max = filters.value.priceMax;
    }

    const r = await axios.get('/api/collections/', { params });
    collections.value = r.data;
    page.value = 0;
    loading.value = false;
}

async function fetchPurchases() {
    loading.value = true;
    const r = await axios.get('/api/purchase/');
    loading.value = false;
    purchases.value = r.data;
}

function isPurchased(collection) {
    for (let purchase of purchases.value) {
        if (purchase.collection === collection.id) {
            return true;
        }
    }
    return false;
}

async function fetchFilms() {
    const r = await axios.get('/api/films/');
    films.value = r.data;
}

async function fetchUsers() {
    loading.value = true;
    const r = await axios.get('/api/users/');
    users.value = r.data;
    loading.value = false;
}

async function fetchStats() {
    const r = await axios.get('/api/collections/stats');
    countOfCollections.value = r.data.count;
    avgPriceOfCollections.value = r.data.avg;
    maxPriceOfCollections.value = r.data.max;
    minPriceOfCollections.value = r.data.min;
}

async function onLoadClick() {
    await Promise.all([
        fetchCollections(),
        fetchFilms(),
        fetchUsers(),
        fetchStats(),
        fetchPurchases(),
    ]);
}

onBeforeMount(() => {
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    onLoadClick();
});

async function onCollectionAdd() {
    console.log('Отправляемые данные:', collectionToAdd.value);
    console.log('Массив films:', collectionToAdd.value.films);
    await axios.post('/api/collections/', {
        ...collectionToAdd.value,
    });

    collectionToAdd.value = { films: [], name: '', price: null };
    await fetchCollections();
    await fetchStats();
}

async function onRemoveCollection(collection) {
    await axios.delete(`/api/collections/${collection.id}/`);
    await fetchCollections();
    await fetchStats();
}

async function onCollectionEditClick(collection) {
    collectionToEdit.value = {
        ...collection,
        films: collection.films.map(film =>
            typeof film === 'object' ? film.id : film
        ),
    };
}

async function onUpdateCollection() {
    await axios.patch(
        `/api/collections/${collectionToEdit.value.id}/`,
        {
            ...collectionToEdit.value,
        }
    );

    await fetchCollections();
    await fetchStats();
}

async function onFilterChange() {
    fetchCollections()
}


async function onBuyCollectionClick(collection) {
    const r = await axios.post(`/api/purchase/`, {
        collection: collection.id,
    });
    console.log(r.data);
    fetchPurchases();
}

</script>

<template>
    <div
        class="modal fade"
        id="editCollectionModal"
        tabindex="-1"
        aria-hidden="true"
    >
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Редактировать коллекцию</h5>
                    <button
                        type="button"
                        class="btn-close"
                        data-bs-dismiss="modal"
                        aria-label="Закрыть"
                    ></button>
                </div>

                <div class="modal-body">
                    <div class="form-floating mb-3">
                        <input
                            type="text"
                            class="form-control"
                            v-model="collectionToEdit.name"
                            required
                        />
                        <label>Название коллекции</label>
                    </div>

                    <div class="form-floating mb-3">
                        <select
                            class="form-select"
                            v-model="collectionToEdit.films"
                            multiple
                            required
                        >
                            <option
                                v-for="film in films"
                                :key="film.id"
                                :value="film.id"
                            >
                                {{ film.name }}
                            </option>
                        </select>
                        <label>Фильмы</label>
                    </div>

                    <div class="form-floating">
                        <input
                            type="number"
                            min="0"
                            max="9999"
                            step="1"
                            class="form-control"
                            v-model.number="collectionToEdit.price"
                            required
                        />
                        <label>Цена</label>
                    </div>
                </div>

                <div class="modal-footer">
                    <button
                        type="button"
                        class="btn btn-secondary"
                        data-bs-dismiss="modal"
                    >
                        Отмена
                    </button>

                    <button
                        type="button"
                        class="btn btn-secondary"
                        data-bs-dismiss="modal"
                        @click="onUpdateCollection"
                    >
                        Сохранить
                    </button>
                </div>
            </div>
        </div>
    </div>

    <div class="container">
        <div v-if="loading">Загрузка...</div>


        <div v-if="is_superuser" class="card mb-4 mt-4">
            <div class="card-body">
                <h5 class="card-title mb-3">Добавить коллекцию</h5>

                <form @submit.prevent.stop="onCollectionAdd">
                    <div class="row g-3 align-items-end mb-3">
                        <div class="col-md-4">
                            <label class="form-label">Название коллекции</label>
                            <input
                                type="text"
                                class="form-control"
                                v-model="collectionToAdd.name"
                                required
                            />
                        </div>

                        <div class="col-md-5">
                            <label class="form-label">Фильмы</label>
                            <select
                                class="form-select"
                                v-model="collectionToAdd.films"
                                multiple
                                required
                            >
                                <option
                                    v-for="film in films"
                                    :key="film.id"
                                    :value="film.id"
                                >
                                    {{ film.name }}
                                </option>
                            </select>
                        </div>

                        <div class="col-md-3">
                            <label class="form-label">Цена</label>
                            <input
                                type="number"
                                step="0.01"
                                class="form-control"
                                v-model.number="collectionToAdd.price"
                                required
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
            <div class="mt-4"><strong>Статистика</strong></div>
            <div>Количество коллекций: {{ countOfCollections }}</div>
            <div>Средняя цена: {{ avgPriceOfCollections }}</div>
            <div>Максимальная цена: {{ maxPriceOfCollections }}</div>
            <div>Минимальная цена: {{ minPriceOfCollections }}</div>
        </div>

        <div class="card mb-3 mt-3">
            <div class="card-body">
                <h5 class="card-title mb-3">Фильтры</h5>

                <div class="row g-2">
                    <div class="col-md-4">
                        <label class="form-label">Название</label>
                        <input
                            type="text"
                            class="form-control"
                            v-model="filters.name"
                            @change="fetchCollections"
                            placeholder="Поиск по названию"
                        />
                    </div>

                    <div class="col-md-4">
                        <label class="form-label">Цена от</label>
                        <input
                            type="number"
                            class="form-control"
                            v-model="filters.priceMin"
                            @change="fetchCollections"
                        />
                    </div>

                    <div class="col-md-4">
                        <label class="form-label">Цена до</label>
                        <input
                            type="number"
                            class="form-control"
                            v-model="filters.priceMax"
                            @change="fetchCollections"
                        />
                    </div>
                </div>
            </div>
        </div>


        <strong><div>Коллекции</div></strong>

        <div v-if="is_superuser" class="row">
            <select class="form-select" v-model="userIdTofilter" @change="onFilterChange">
                <option :value="null">Все пользователи</option>
                <option :value="user.id" v-for="user in users">{{ user.username }}</option>
            </select>
        </div>

        <div v-for="collection in filteredCollections" :key="collection.id" class="show-block">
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
                v-if="!isPurchased(collection) && is_authenticated"
                class="btn btn-primary"
                @click="onBuyCollectionClick(collection)"
            >
                <i class="bi bi-bag"></i>
            </button>

            <button
                v-if="is_superuser"
                class="btn btn-success"
                data-bs-toggle="modal"
                data-bs-target="#editCollectionModal"
                @click="onCollectionEditClick(collection)"
            >
                <i class="bi bi-pencil"></i>
            </button>

            <button
                 v-if="is_superuser"
                class="btn btn-danger"
                @click="onRemoveCollection(collection)"
            >
                <i class="bi bi-x"></i>
            </button>
        </div>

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