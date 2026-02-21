<script setup lang="ts">
	import * as z from 'zod'
	import type { FormSubmitEvent, AuthFormField } from '@nuxt/ui'

	definePageMeta({
		middleware: ['auth'],
		// or middleware: 'auth'
	})

	useHead({
		title: 'Register - CV Roaster',
		meta: [
			{ name: 'description', content: 'Roast your CV here.' },
		]
	})

	// type LoginResponse = { access_token: string; token_type: string };
	const jwt_token = useState<{ access_token: string; token_type: string } | null>('jwt_token', () => null)
	const isLoading = ref(false)
	const config = useRuntimeConfig()	

	const toast = useToast()
	
	const fields: AuthFormField[] = [
        {
            name: 'name',
            type: 'string',
            label: 'Name',
            placeholder: 'Enter your name',
            required: true
        },
        {
            name: 'age',
            type: 'int',
            label: 'Age',
            placeholder: 'Enter your age',
            required: true
        },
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
    ]

	const schema = z.object({
		name: z.string('Name is required'),
		age: z.coerce.number().int().min(18, '18+ only').max(70, '70 Below only. Not for living fossils'),
		email: z.email('Invalid email'),
		password: z.string('Password is required').min(8, 'Must be at least 8 characters'),
		remember: z.boolean().optional()
	})

	function registerSuccess() {
		toast.add({
			title: 'Success',
			description: 'Welcome to CV Roaster.',
			color: 'success'
		})
	}

	type Schema = z.output<typeof schema>

	async function onSubmit(payload: FormSubmitEvent<any>) {
		const payload_data = payload.data as Schema
		isLoading.value = true
		try {

			const data = await $fetch(`${config.public.fast_api}/api/v1/auth/create-user`,{
				method: 'POST',
				// body: body,
                body: {
                    name: payload_data.name,
                    age: payload_data.age,
                    email: payload_data.email,
                    password: payload_data.password
                },
			})
			registerSuccess()

		} catch (error: any) {
            const errorMessage = error.data?.detail || "Something went wrong"
    
            toast.add({
                title: 'Registration Failed',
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
        <!-- <p>{{ jwt_token }}</p>/ -->
        <UPageCard class="w-full max-w-md">
            <UAuthForm
            :schema="schema"
            title="Register"
            description="Enter your credentials to create your account."
            icon="i-lucide-user"
            :fields="fields"
            @submit="onSubmit"
            />
            <p class="text-sm text-gray-500 text-center">
				By creating an account, you agree to be roasted.
			</p>
			
			<UProgress v-if="isLoading" />
			<USeparator label="Have an account already?" />
			<UButton 
				class="w-min justify-self-center "
				icon="i-lucide-rocket"
				color="secondary"
				to="/login" 
				label="Log in" 
			/>

        </UPageCard>
    </div>
</template>