import { createContext, useEffect, useState } from "react"
import { getCurrentUser } from "../services/api"

const AuthContext = createContext(null)

export const AuthProvider = ({children}) => {
    const [user, setUser] = useState(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        // Check if user if logged in on mount
        const token = localStorage.getItem('token')
        if (token) {
            loadUser()
        } else {
            setLoading(false)
        }
    },[])

    const loadUser = async () => {
        try {
            const userData = await getCurrentUser()
            setUser(userData)
        } catch (error) {
            console.error("Failed to load user:", error)
            localStorage.removeItem('token')
        } finally {
            setLoading(false)
        }
    }

    const loginUser = (token) => {
        localStorage.setItem('token', token)
        loadUser()
    }

    const logoutUser = () => {
        localStorage.removeItem('token')
        setUser(null)
        window.location.href = '/login'
    }
    
  return (
    <AuthContext.Provider value={{ user, loading, loginUser, logoutUser, loadUser }}>
        {children}
    </AuthContext.Provider>
  )
}

