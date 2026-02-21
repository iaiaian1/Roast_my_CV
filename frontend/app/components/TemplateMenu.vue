<script setup lang="ts">
    const route = useRoute()
    const currentLabel = ref('CV Roaster')

    const items = computed(() => [
    [
        {
            label: 'Home',
            to: '/',
            icon: 'i-lucide-flame',
            onSelect() {
                currentLabel.value = 'Home'
            }
        },
        {
            label: 'Login',
            to: '/login',
            icon: 'i-lucide-file-text',
            checked: route.path === '/login',
            onSelect() {
                currentLabel.value = 'Login'
            }
        },
        {
            label: 'Register',
            to: '/register',
            icon: 'i-lucide-file-text',
            onSelect() {
                currentLabel.value = 'Register'
            }
        },
        {
            label: 'CV Roaster',
            to: '/roaster',
            icon: 'i-lucide-flame',
            onSelect() {
                currentLabel.value = 'CV Roaster'
            }
        },
    ]
    ])
</script>

<template>
  <UDropdownMenu
    v-slot="{ open }"
    :items="items"
    :content="{ align: 'start' }"
    :ui="{ content: 'min-w-fit' }"
    size="sm"
  >
    <UButton
      :label="currentLabel"
      variant="subtle"
      trailing-icon="i-lucide-chevron-down"
      size="sm"
      class="-mb-[6px] font-semibold rounded-full truncate"
      :class="['bg-primary/15']"
      :ui="{
        trailingIcon: ['transition-transform duration-200', open ? 'rotate-180' : undefined].filter(Boolean).join(' ')
      }"
    />
  </UDropdownMenu>
</template>
