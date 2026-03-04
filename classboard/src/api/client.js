import axios from 'axios';

// Get base URL for requests.
// In dev: localhost:8000
// In prod: current origin + /api
// In prod: should use current origin
const baseURL = import.meta.env.VITE_API_URL || '/api';


const api = axios.create({
    baseURL,
});

// Request interceptor to attach JWT token
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('cb_token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

export default api;
