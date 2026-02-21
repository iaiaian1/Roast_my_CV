<script setup lang="ts">
    const previewUrl = ref<string | null>(null)
    const selectedFile = ref<File | null>(null)
    const response = ref()
    const toast = useToast()
    const config = useRuntimeConfig()
    const isLoading = ref(false)

    definePageMeta({
        middleware: ['auth'],
        // or middleware: 'auth'
    })

    useHead({
        title: 'CV Roaster',
        meta: [
            { name: 'description', content: 'Roast your CV here.' },
        ]
    })


    function show_preview(){
        if (!selectedFile.value){
            previewUrl.value = null
            return 
        }
        if (previewUrl.value) {
            URL.revokeObjectURL(previewUrl.value)
        }
        previewUrl.value = URL.createObjectURL(selectedFile.value)
    }


    async function sendPDF () {
        if (!selectedFile.value) return alert('Please select a file first')
        isLoading.value = true

        // FormData for files, URLSearchParams for GET
        const formData = new FormData()
        formData.append('file', selectedFile.value)

        try {
            response.value = await $fetch(`${config.public.fast_api}/api/v1/file`, {
                method: 'POST',
                body: formData,
            })

            toast.add({
                title: 'Roasted successfully',
                description: 'CV Roasted.',
                color: 'success'
            })
        } catch (error: any) {
            toast.add({
                title: 'Something went wrong',
                description: error,
                color: 'error'
            })
        } finally {
            isLoading.value = false
        }
    }

    async function logout(){
        const authCookie = useCookie('access_token')
        authCookie.value = null

        toast.add({
			title: 'Logout',
			description: 'Goodbye!',
			color: 'success'
		})

        await navigateTo('/login')
    }

</script>

<template>
    <div class="flex flex-row items-center justify-center gap-4 p-4">
        <UPageCard class="w-200 min-h-100">
            <div v-if="previewUrl">    
                <iframe 
                    v-if="selectedFile?.type === 'application/pdf'"
                    :src="previewUrl" 
                    class="w-full h-80" 
                    frameborder="0"
                    allowfullscreen
                ></iframe>
                <img 
                    v-else-if="selectedFile?.type.startsWith('image/')"
                    :src="previewUrl" 
                    class="w-full h-auto max-h-80 object-contain"
                />
            </div>
        </UPageCard>
        <UPageCard class="flex flex-col items-center justify-center w-200 min-h-100">
            <UFileUpload v-model="selectedFile" class="w-96 min-h-48" @change="show_preview"/>
            <UButton size="xl" @click="sendPDF()">Roast my CV!</UButton>
            <UModal title="Logout?">
                <UButton size="xl" label="Logout" color="neutral" variant="subtle"  />
                <template class="" #body>
                    <div class="flex flex-row items-center justify-center gap-2 ">
                        <UButton size="xl" color="error" trailing-icon="i-lucide-arrow-right" @click="logout()">Yes</UButton>
                    </div>
                </template>
            </UModal>
        </UPageCard>
    </div>
    <UPageCard class="m-4 w-200 justify-self-center">
        <UProgress v-if="isLoading" />
        <p>{{ response?.output_text }}</p>
    </UPageCard>
</template>