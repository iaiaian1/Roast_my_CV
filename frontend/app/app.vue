<script setup>
	import TemplateMenu from './components/TemplateMenu.vue';
	
</script>

<template>
  <UApp>
    <UHeader title="CV Roaster">
      <template #right>
        <div class="flex items-center gap-2 h-full">
            <UColorModeButton />
            <TemplateMenu />
          </div>
      </template>
    </UHeader>

    <UMain>
      <NuxtPage />
    </UMain>

    <USeparator />
    <UFooter>
      <template #left>
        <p class="text-sm text-muted">
          Roast my CV • © {{ new Date().getFullYear() }}
        </p>
      </template>

      <template #right>
        <UButton
          to="https://github.com/iaiaian1/roast_my_cv"
          target="_blank"
          icon="i-simple-icons-github"
          aria-label="GitHub"
          color="neutral"
          variant="ghost"
        />
      </template>
    </UFooter>

  </UApp>
</template>
