import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import api from '../api/client';
import { LogIn, UserPlus, Sparkles, AlertCircle } from 'lucide-react';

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
            setError(err.response?.data?.detail || '오류가 발생했습니다. 입력을 확인해주세요.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-[#0F172A] p-6 transition-colors duration-500">
            <div className="apple-card w-full max-w-[440px] p-10 md:p-12 bg-[#1E293B] border-slate-700/50 shadow-2xl shadow-black/50 overflow-hidden relative">

                {/* Background Sparkle Effect */}
                <div className="absolute -top-24 -right-24 w-48 h-48 bg-indigo-600/10 rounded-full blur-3xl"></div>
                <div className="absolute -bottom-24 -left-24 w-48 h-48 bg-indigo-600/10 rounded-full blur-3xl"></div>

                {/* Branding */}
                <div className="flex flex-col items-center mb-10 text-center relative z-10">
                    <div className="w-16 h-16 bg-indigo-600 rounded-[20px] flex items-center justify-center text-white mb-6 shadow-xl shadow-indigo-500/30">
                        <Sparkles size={32} />
                    </div>
                    <h1 className="text-3xl font-black text-white tracking-tight mb-2">
                        {isLogin ? '반갑습니다' : '시작하기'}
                    </h1>
                    <p className="text-slate-400 font-medium text-sm">ClassBoard 통합 로그인</p>
                </div>

                {error && (
                    <div className="mb-8 p-4 bg-rose-900/30 text-rose-300 rounded-2xl text-xs font-bold border border-rose-800/50 flex items-center gap-3 animate-fade-in-up relative z-10">
                        <AlertCircle size={18} />
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-5 relative z-10">
                    {!isLogin && (
                        <div>
                            <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 pl-1">Name / 성함</label>
                            <input
                                type="text"
                                required
                                value={formData.name}
                                onChange={e => setFormData({ ...formData, name: e.target.value })}
                                className="w-full px-5 py-3.5 rounded-2xl bg-[#0F172A] border border-slate-700/50 focus:bg-[#0F172A] focus:outline-none focus:ring-4 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all font-medium text-white placeholder-slate-600"
                                placeholder="성함을 입력하세요"
                            />
                        </div>
                    )}

                    <div>
                        <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 pl-1">Email / 이메일</label>
                        <input
                            type="email"
                            required
                            value={formData.email}
                            onChange={e => setFormData({ ...formData, email: e.target.value })}
                            className="w-full px-5 py-3.5 rounded-2xl bg-[#0F172A] border border-slate-700/50 focus:bg-[#0F172A] focus:outline-none focus:ring-4 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all font-medium text-white placeholder-slate-600"
                            placeholder="student@school.com"
                        />
                    </div>

                    <div>
                        <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 pl-1">Password / 비밀번호</label>
                        <input
                            type="password"
                            required
                            minLength={4}
                            value={formData.password}
                            onChange={e => setFormData({ ...formData, password: e.target.value })}
                            className="w-full px-5 py-3.5 rounded-2xl bg-[#0F172A] border border-slate-700/50 focus:bg-[#0F172A] focus:outline-none focus:ring-4 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all font-medium text-white placeholder-slate-600"
                            placeholder="••••••••"
                        />
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-indigo-800 text-white font-black py-4 rounded-2xl shadow-xl shadow-indigo-600/20 hover:shadow-indigo-600/40 hover:-translate-y-1 transition-all flex items-center justify-center gap-2 active:scale-95 mt-4 group"
                    >
                        {loading ? (
                            <span className="w-6 h-6 border-3 border-white/30 border-t-white rounded-full animate-spin" />
                        ) : isLogin ? (
                            <><LogIn size={20} className="group-hover:translate-x-0.5 transition-transform" /> 로그인</>
                        ) : (
                            <><UserPlus size={20} className="group-hover:-translate-y-0.5 transition-transform" /> 계정 만들기</>
                        )}
                    </button>
                </form>

                <div className="mt-10 pt-8 border-t border-slate-700/50 text-center relative z-10">
                    <p className="text-sm font-medium text-slate-500 mb-3">
                        {isLogin ? "아직 계정이 없으신가요?" : "이미 계정이 있으신가요?"}
                    </p>
                    <button
                        type="button"
                        onClick={() => { setIsLogin(!isLogin); setError(''); }}
                        className="text-indigo-400 font-black hover:text-white transition-colors duration-200"
                    >
                        {isLogin ? "무료로 회원가입 시작하기" : "기존 계정으로 로그인"}
                    </button>
                </div>
            </div>
        </div>
    );
}
