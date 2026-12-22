<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const { is_authenticated } = storeToRefs(profileStore);


const totp_url = ref('');
const key = ref('');
const status = ref('');

async function onGenerateClick() {
    const r = await axios.post('/api/profile/refresh-totp/');
    totp_url.value = r.data.url;
}

async function checkKey() {
    const r = await axios.post('/api/profile/validate-totp/', {
        key: key.value,
    });
    status.value = r.data.status;
}
</script>

<template>
    <div class="container mt-3 totp-block">
        <template v-if="is_authenticated">
            <h5 class="totp-title">Двухфакторная аутентификация</h5>

            <button class="btn btn-primary" @click="onGenerateClick">
                Сгенерировать код
            </button>

            <div v-if="totp_url" class="totp-qr">
                <QrcodeVue :value="totp_url" size="250" />
            </div>

            <div class="totp-row">
                <input class="form-control" type="text" v-model="key" />
                <button class="btn btn-success" @click="checkKey">
                    Подтвердить
                </button>
            </div>

            <div v-if="status" class="totp-status" :class="status">
                {{ status }}
            </div>
        </template>

        <div v-else class="totp-auth-required">
            <p>Войдите в аккаунт</p>
            <router-link to="/login" class="btn btn-primary">Войти</router-link>
        </div>
    </div>
</template>

<style scoped>
.totp-block {
    max-width: 420px;
    display: grid;
    gap: 12px;
}

.totp-title {
    text-align: center;
}

.totp-qr {
    text-align: center;
}

.totp-row {
    display: flex;
    gap: 8px;
}

.totp-status {
    text-align: center;
    font-weight: 500;
}

.totp-status.ok {
    color: #198754;
}

.totp-status.restricted {
    color: #dc3545;
}
</style>