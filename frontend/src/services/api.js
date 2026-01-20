import axios from "axios";

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    }
})

// Add token to requests if it exists
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config;
})

// Handle 401 errors (token expired)
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem('token');
            window.location.href = '/login'
        }
        return Promise.reject(error);
    }
)


// ============================== AUTH ENDPOINTS ==============================

export const register = async (userData) => {
    const response = await api.post('/auth/register', userData);
    return response.data;
}

export const login = async (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);

    const response = await api.post(`${API_BASE_URL}/auth/login`, formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
    return response.data;
}

export const getCurrentUser = async () => {
    const response = await api.get('/auth/me')
    return response.data;
}

export const changePassword = async (passwordData) => {
    const response = await api.post('/auth/password/change', passwordData)
    return response.data;
}


// ============================== USER ENDPOINTS ==============================

export const getUser = async (userId) => {
    const response = await api.get(`/users/${userId}`)
    return response.data;
}

export const updateProfile = async (userData) => {
    const response = await api.patch('/users/me', userData)
    return response.data;
}

// ============================== POST ENDPOINTS ==============================

export const createPost = async (imageFile, caption) => {
    const formData = new FormData();
    formData.append('image', imageFile)
    if (caption) {
        formData.append('caption', caption)
    }

    const response = await api.post("/posts/", formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data;
}

export const getPosts = async (skip = 0, limit = 20, userId = null) => {
    const params = { skip, limit };
    if (userId) params.user_id = userId;

    const response = await api.get("/posts/", { params })
    return response.data;
}

export const getPost = async (postId) => {
    const response = await api.get(`/posts/${postId}`)
    return response.data;
}

export const updatePost = async (postId, caption) => {
    const response = await api.patch(`/posts/${postId}`, { caption })
    return response.data;
}

export const deletePost = async (postId) => {
    const response = await api.delete(`/posts/${postId}`)
    return response.data;
}

export const likePost = async (postId) => {
    const response = await api.post(`/posts/${postId}/like`)
    return response.data;
}

export const unlikePost = async (postId) => {
    const response = await api.delete(`/posts/${postId}/like`)
    return response.data;
}

// ============================== COMMENT ENDPOINTS ==============================

export const createComment = async (postId, content) => {
    const response = await api.post('/comments/', { post_id: postId, content })
    return response.data;
}

export const getComments = async (postId) => {
    const response = await api.get(`/comments/post/${postId}`);
    return response.data;
}

export const deleteComment = async (commentId) => {
    const response = await api.delete(`/comments/${commentId}`);
    return response.data;
}

export default api;