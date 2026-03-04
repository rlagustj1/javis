import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import api from '../api/client';
import clsx from 'clsx';
import { LogIn, UserPlus } from 'lucide-react';

export default function Login() {
    const [isLogin, setIsLogin] = useState(true);
    const [formData, setFormData] = useState({ email: '', password: '', name: '' });
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const { login } = useAuthStore();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            if (isLogin) {
                const res = await api.post('/cb/login', { email: formData.email, password: formData.password });
                login(res.data.user, res.data.access_token);
                navigate('/');
            } else {
                const res = await api.post('/cb/register', formData);
                login(res.data.user, res.data.access_token);
                navigate('/');
            }
        } catch (err) {
            setError(err.response?.data?.detail || '오류가 발생했습니다.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
            <div className="glass p-8 w-full max-w-md rounded-2xl shadow-2xl relative overflow-hidden">

                {/* Background glow effects */}
                <div className="absolute top-0 left-0 w-full h-2 bg-gradient-to-r from-blue-500 to-indigo-600"></div>
                <div className="absolute -top-16 -right-16 w-32 h-32 bg-blue-400 rounded-full blur-3xl opacity-20"></div>
                <div className="absolute -bottom-16 -left-16 w-32 h-32 bg-indigo-500 rounded-full blur-3xl opacity-20"></div>

                <div className="text-center mb-10 z-10 relative">
                    <h1 className="text-4xl font-extrabold pb-2 bg-gradient-to-r from-blue-600 to-indigo-700 bg-clip-text text-transparent mb-2">
                        ClassBoard
                    </h1>
                    <p className="text-slate-500 font-medium">우리반 통합 관리 시스템</p>
                </div>

                {error && (
                    <div className="mb-6 p-3 bg-red-50 text-red-600 rounded-lg text-sm font-medium border border-red-200">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="flex flex-col gap-5 relative z-10">
                    {!isLogin && (
                        <div>
                            <label className="block text-sm font-semibold text-slate-700 mb-1">이름</label>
                            <input
                                type="text"
                                required
                                value={formData.name}
                                onChange={e => setFormData({ ...formData, name: e.target.value })}
                                className="w-full px-4 py-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 transition-all shadow-sm"
                                placeholder="홍길동"
                            />
                        </div>
                    )}

                    <div>
                        <label className="block text-sm font-semibold text-slate-700 mb-1">이메일</label>
                        <input
                            type="email"
                            required
                            value={formData.email}
                            onChange={e => setFormData({ ...formData, email: e.target.value })}
                            className="w-full px-4 py-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 transition-all shadow-sm"
                            placeholder="student@example.com"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-semibold text-slate-700 mb-1">비밀번호</label>
                        <input
                            type="password"
                            required
                            minLength={4}
                            value={formData.password}
                            onChange={e => setFormData({ ...formData, password: e.target.value })}
                            className="w-full px-4 py-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 transition-all shadow-sm"
                            placeholder="••••••••"
                        />
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="mt-4 w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-bold py-3.5 px-4 rounded-xl shadow-lg shadow-blue-500/30 hover:shadow-blue-500/50 hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 active:translate-y-0"
                    >
                        {loading ? (
                            <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        ) : isLogin ? (
                            <><LogIn size={20} /> 로그인</>
                        ) : (
                            <><UserPlus size={20} /> 회원가입</>
                        )}
                    </button>
                </form>

                <div className="mt-8 text-center relative z-10">
                    <p className="text-sm text-slate-500 mb-2">
                        {isLogin ? "계정이 없으신가요?" : "이미 계정이 있으신가요?"}
                    </p>
                    <button
                        type="button"
                        onClick={() => { setIsLogin(!isLogin); setError(''); }}
                        className="text-blue-600 font-bold hover:text-indigo-700 transition"
                    >
                        {isLogin ? "회원가입 하기" : "로그인 하기"}
                    </button>
                </div>
            </div>
        </div>
    );
}
