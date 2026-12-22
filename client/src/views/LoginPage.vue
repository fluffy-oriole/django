<script setup>
import { ref } from 'vue';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';


const profileStore = useProfileStore();
const {
    is_authenticated,

} = storeToRefs(profileStore)

const username = ref('');
const password = ref('');

async function onLoginClick() {
    profileStore.login(username.value, password.value);
}

</script>

<template>
    <div class="d-flex justify-content-center p-4">
        <form v-if="!is_authenticated" class="login-form" @submit.prevent.stop="onLoginClick">
            <h5 class="text-center mb-3">Вход</h5>

            <div class="mb-3">
                <label class="form-label" for="loginInput">Логин</label>
                <input
                    id="loginInput"
                    v-model="username"
                    required
                    type="text"
                    class="form-control"
                />
            </div>

            <div class="mb-3">
                <label class="form-label" for="passwordInput">Пароль</label>
                <input
                    id="passwordInput"
                    v-model="password"
                    required
                    type="password"
                    class="form-control"
                />
            </div>

            <button type="submit" class="btn btn-primary w-100">
                Войти
            </button>
        </form>
        <div v-if="is_authenticated">Вы уже вошли в аккаунт</div>
    </div>
</template>

<style scoped>
.login-form {
    width: 350px;
}
</style>

<style>

</style>