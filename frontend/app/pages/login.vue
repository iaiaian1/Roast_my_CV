<script setup lang="ts">
	import * as z from 'zod'
	import type { FormSubmitEvent, AuthFormField } from '@nuxt/ui'

	definePageMeta({
		middleware: ['auth'],
		// or middleware: 'auth'
	})

	useHead({
		title: 'Login - CV Roaster',
		meta: [
			{ name: 'description', content: 'Roast your CV here.' },
		]
	})

	type LoginResponse = { access_token: string; token_type: string };
	const config = useRuntimeConfig()	
	const jwt_token = useState<{ access_token: string; token_type: string } | null>('jwt_token', () => null)
	const isLoading = ref(false)

	const toast = useToast()
	
	const fields: AuthFormField[] = [
		{
			name: 'email',
			type: 'email',
			label: 'Email',
			placeholder: 'Enter your email',
			required: true
		}, 
		{
			name: 'password',
			label: 'Password',
			type: 'password',
			placeholder: 'Enter your password',
			required: true
		}, 
		{
			name: 'remember',
			label: 'Remember me',
			type: 'checkbox'
		}
	]

	const schema = z.object({
		email: z.email('Invalid email'),
		password: z.string('Password is required').min(8, 'Must be at least 8 characters'),
		remember: z.boolean().optional()
	})

	function loginSuccess() {
		toast.add({
			title: 'Success',
			description: 'Welcome to CV Roaster.',
			color: 'success'
		})
	}

	type Schema = z.output<typeof schema>

	async function onSubmit(payload: FormSubmitEvent<Schema>) {
		isLoading.value = true
		try {
			const body = new URLSearchParams()
			body.append('username', payload.data.email)
        	body.append('password', payload.data.password)

			const data = await $fetch<LoginResponse>(`${config.public.fast_api}/api/v1/auth/login`,{
				method: 'POST',
				body: body,
			})

			jwt_token.value = data
			const tokenString = data.access_token

			if (payload.data.remember) {
				const authCookie = useCookie('access_token', {
					// 7 days
					maxAge: 60 * 60 * 24 * 7,
					path: '/',
					sameSite: 'lax'
				})
				authCookie.value = tokenString

			} else {
				const authCookie = useCookie('access_token', {
					// 7 days
					path: '/',
					sameSite: 'lax'
				})
				authCookie.value = tokenString
			}
			isLoading.value = false
			loginSuccess()
			await navigateTo('/roaster')

		} catch (error: any) {
			const errorMessage = error.data?.detail || "Something went wrong"
    
            toast.add({
                title: 'Login Failed',
                description: errorMessage,
                color: 'error'
            })
		} finally {
			isLoading.value = false
		}
	}
</script>

<template>
	<div class="flex flex-col items-center justify-center gap-4 p-4">
		<UPageCard class="w-full max-w-md">
			<UAuthForm
			:schema="schema"
			title="Login"
			description="Enter your credentials to access your account."
			icon="i-lucide-user"
			:fields="fields"
			@submit="onSubmit"
			/>
			<p class="text-sm text-gray-500 text-center">
				By continuing, you agree to be roasted.
			</p>
			
			<UProgress v-if="isLoading" />
			<USeparator label="Don't have an account?" />
			<UButton 
				class="w-min justify-self-center "
				icon="i-lucide-rocket"
				color="secondary"
				to="/register" 
				label="Sign up" 
			/>
			
		</UPageCard>
	</div>
</template>