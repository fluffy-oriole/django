<script setup>
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';


const profileStore = useProfileStore();
const {
    is_authenticated,
    user_name,
    is_superuser,

} = storeToRefs(profileStore)


async function onLogoutButtonClick() {
    profileStore.logout();
}

</script>

<template>
<nav class="navbar navbar-expand-lg navbar-light bg-light">
    <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNavDropdown" aria-controls="navbarNavDropdown" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse justify-content-between" id="navbarNavDropdown">
        <ul class="navbar-nav">
            <li class="nav-item active">
                <router-link class="nav-link" to="/">Фильмы</router-link>
            </li>
            <li v-if="is_superuser" class="nav-item">
                <router-link class="nav-link" to="/genres">Жанры</router-link>
            </li>
            <li v-if="is_superuser" class="nav-item">
                <router-link class="nav-link" to="/reviews">Отзывы</router-link>
            </li>
            <li v-if="is_superuser" class="nav-item">
                <router-link class="nav-link" to="/directors">Режиссеры</router-link>
            </li>
            <li v-if="is_superuser" class="nav-item">
                <router-link class="nav-link" to="/actors">Актеры</router-link>
            </li>
            <li class="nav-item">
                <router-link class="nav-link" to="/collections">Коллекции</router-link>
            </li>
            
            <li class="nav-item">
                <router-link class="nav-link" to="/my-collections">Мои коллекции</router-link>
            </li>
        </ul>
        <div role="search" class="d-flex align-items-center gap-2">
            <span v-if="is_authenticated" class="navbar-text">
                Пользователь: {{ user_name }}
            </span>

            <router-link class="btn btn-outline-success" to="/totp">TOTP</router-link>

            <button
                v-if="is_authenticated"
                class="btn btn-outline-success"
                @click="onLogoutButtonClick"
            >
                Выйти
            </button>

            <a
                v-if="!is_authenticated"
                class="btn btn-outline-success"
                href="/login"
            >
                Вход
            </a>
        </div>
        
            
        
        <ul class="navbar-nav">
            <li class="nav-item dropdown" v-if="is_superuser">
                <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                    Пользователь
                </a>
                <ul class="dropdown-menu">
                    <li><a class="dropdown-item" href="/admin">Админка</a></li>
                </ul>
            </li>
        </ul>
    </div>
</nav>
</template>