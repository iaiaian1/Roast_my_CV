<script setup>
    useHead({
		title: 'CV Roaster',
		meta: [
			{ name: 'description', content: 'Roast your CV here.' },
		]
	})
</script>
<template>
    <div>
    <UPageHero
        title="Roast my CV"
        description="Demo app with no real world purpose aside from saying I can code a little in Nuxt and FastAPI. NuxtUI used for the beautiful UI."
        headline="FastAPI + Nuxt + AI silliness"
        :links="[{
        label: 'Login',
        to: '/login',
        trailingIcon: 'i-lucide-arrow-right',
        }, {
        label: 'Register',
        to: '/register',
        icon: 'lucide:cat',
        size: 'xl',
        color: 'neutral',
        variant: 'subtle'
        }]"
    />
    </div>
</template>
