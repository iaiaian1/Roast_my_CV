export default defineNuxtRouteMiddleware(async (to, from) => {
    const token = useCookie('access_token').value
    const publicRoutes = ['/login', '/register']
    const userData = useState('userData');
    const toast = useToast()

    // 1. If no token and trying to access a private page
    if (!token && !publicRoutes.includes(to.path)) {
        toast.add({
            title: 'No access',
            description: 'Login first',
            color: 'error'
        })
        return navigateTo('/login')
    }

    // 2. If token exists, verify it with FastAPI
    if (token) {
    try {
        // Call your /me endpoint
        const res = await $fetch<{}>('http://localhost:8000/api/v1/auth/me', {
            headers: {
                Authorization: `Bearer ${token}`
            }
        })

        userData.value = res
        
        // If they are logged in and try to go to /login, send them to home
        if (publicRoutes.includes(to.path)) {
            return navigateTo('/')
        }
    } catch (error) {
        // Token is invalid/expired! Clear the cookie and redirect
        const authCookie = useCookie('access_token')
        authCookie.value = null

        toast.add({
            title: 'Credentials expired',
            description: 'Re-enter credentials first',
            color: 'error'
        })
        
        if (!publicRoutes.includes(to.path)) {
            return navigateTo('/login')
        }
    }
    }
})