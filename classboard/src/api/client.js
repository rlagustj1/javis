import axios from 'axios';

// Get base URL for requests.
// Ensure dynamic detection for cross-device support (subcom vs maincom)
// VITE_API_URL이 없으면 호스트:포트 조합을 동적으로 생성
const baseURL = import.meta.env.VITE_API_URL
    || (typeof window !== 'undefined' ? `${window.location.protocol}//${window.location.hostname}:8000` : '/api');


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
