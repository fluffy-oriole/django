<script setup>
import axios from 'axios';
import { ref } from 'vue';
import QrcodeVue from 'qrcode.vue';

const totp_url = ref('')

const key = ref('')
const status = ref('')

async function onGenerateClick() {
    let r = await axios.post('api/profile/refresh-totp/')
    totp_url.value = r.data.url;
}

async function checkKey() {
    let r = await axios.post('api/profile/validate-totp/', {
        key: key.value
    });
    status.value = r.data.status;
    console.log(status.value)
}

</script>
<template>
    <div class="container mt-3" style="display: grid; gap: 8px">
        <button class="btn btn-primary" @click="onGenerateClick">Сгенерировать код</button>
        <QrcodeVue v-if="totp_url" :value="totp_url" size="300"/>
        <div class="row" style="gap: 4px;">
            <input class="form-control col" type="text" v-model="key">
            <button @click="checkKey" class="btn btn-success col-auto">Подтвердить</button>
        </div>
        {{ status }}
    </div>
    
</template>

<style>

</style>