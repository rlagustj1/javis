import { useEffect } from 'react';
import { useNavigate, Outlet } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import api from '../api/client';

export default function ProtectedRoute() {
    const { isAuthenticated, setUser, logout } = useAuthStore();
    const navigate = useNavigate();

    useEffect(() => {
        // 백엔드로 사용자 검증 및 정보 가져오기 시도
        const fetchUser = async () => {
            try {
                const res = await api.get('/cb/me');
                setUser(res.data);
            } catch (err) {
                logout();
                navigate('/login', { replace: true });
            }
        };

        if (isAuthenticated) {
            fetchUser();
        } else {
            navigate('/login', { replace: true });
        }
    }, [isAuthenticated, navigate, setUser, logout]);

    if (!isAuthenticated) return null;

    return <Outlet />;
}
