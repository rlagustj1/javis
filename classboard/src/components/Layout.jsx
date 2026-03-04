import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { LogOut, Calendar, Home, FileText, MessageSquare, Menu, User, Sparkles } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import clsx from 'clsx';
import { useState, useEffect } from 'react';


const navItems = [
    { path: '/', label: '홈', icon: Home },
    { path: '/calendar', label: '학사일정', icon: Calendar },
    { path: '/materials', label: '자료실', icon: FileText },
    { path: '/suggestions', label: '건의함', icon: MessageSquare },
];

export default function Layout() {
    const { user, logout } = useAuthStore();
    const navigate = useNavigate();
    const location = useLocation();
    const [menuOpen, setMenuOpen] = useState(false);
    const [isDark, setIsDark] = useState(() => {
        const saved = localStorage.getItem('cb_theme');
        return saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches);
    });

    useEffect(() => {
        if (isDark) {
            document.documentElement.classList.add('dark');
            localStorage.setItem('cb_theme', 'dark');
        } else {
            document.documentElement.classList.remove('dark');
            localStorage.setItem('cb_theme', 'light');
        }
    }, [isDark]);

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-[var(--bg-main)] flex flex-col text-[var(--text-main)] transition-colors duration-300">
            {/* Header */}
            <nav className="sticky top-0 z-50 bg-[var(--nav-bg)] backdrop-blur-md border-b border-slate-200/60 dark:border-slate-800/60 px-6 py-4 flex items-center justify-between">
                <div className="flex items-center gap-6">
                    <button
                        className="md:hidden p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                        onClick={() => setMenuOpen(!menuOpen)}
                    >
                        <Menu size={24} className="text-slate-600 dark:text-slate-400" />
                    </button>
                    <Link to="/" className="flex items-center gap-2 group">
                        <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white shadow-lg shadow-indigo-500/20 group-hover:rotate-6 transition-transform">
                            <Sparkles size={18} />
                        </div>
                        <span className="text-xl font-black text-slate-900 dark:text-white tracking-tight">
                            ClassBoard
                        </span>
                    </Link>
                </div>

                {/* Desktop Nav */}
                <div className="hidden md:flex items-center gap-1 bg-slate-100/50 dark:bg-slate-800/50 p-1 rounded-2xl border border-slate-200/40 dark:border-slate-700/40">
                    {navItems.map(({ path, label, icon: Icon }) => {
                        const active = location.pathname === path;
                        return (
                            <Link
                                key={path}
                                to={path}
                                className={clsx(
                                    'flex items-center gap-2 px-5 py-2.5 rounded-xl transition-all duration-300 text-sm font-bold',
                                    active
                                        ? 'bg-white dark:bg-slate-700 text-indigo-600 dark:text-indigo-400 shadow-sm shadow-black/5'
                                        : 'text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 hover:bg-white/50 dark:hover:bg-slate-800/50'
                                )}
                            >
                                <Icon size={16} />
                                <span>{label}</span>
                            </Link>
                        );
                    })}
                </div>

                <div className="flex items-center gap-3">
                    {/* Theme Toggle */}
                    <button
                        onClick={() => setIsDark(!isDark)}
                        className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 hover:text-indigo-600 dark:hover:text-indigo-400 transition-all border border-transparent hover:border-slate-200 dark:hover:border-slate-700"
                        title={isDark ? '라이트 모드' : '다크 모드'}
                    >
                        {isDark ? <span className="block text-xl">☀️</span> : <span className="block text-xl">🌙</span>}
                    </button>

                    {user ? (
                        <div className="flex items-center gap-2">
                            <div className="hidden sm:flex flex-col items-end mr-1 text-right">
                                <span className="text-xs font-bold text-slate-900 dark:text-slate-200">{user.name}</span>
                                <span className="text-[10px] text-slate-400 dark:text-slate-500 font-bold uppercase tracking-tighter">
                                    {user.role === 'admin' ? 'Administrator' : 'Student'}
                                </span>
                            </div>
                            <button
                                onClick={handleLogout}
                                className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/30 transition-all border border-transparent hover:border-rose-100 dark:hover:border-rose-900/50"
                                title="로그아웃"
                            >
                                <LogOut size={20} />
                            </button>
                        </div>
                    ) : (
                        <Link
                            to="/login"
                            className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2.5 rounded-2xl text-sm font-bold shadow-lg shadow-indigo-500/20 transition-all transform hover:-translate-y-0.5 active:scale-95"
                        >
                            로그인
                        </Link>
                    )}
                </div>
            </nav>

            {/* Mobile Menu Dropdown */}
            {menuOpen && (
                <div className="md:hidden fixed inset-0 z-40 bg-white/95 backdrop-blur-md pt-24 px-6 animate-fade-in-up">
                    <div className="flex flex-col gap-4">
                        {navItems.map(({ path, label, icon: Icon }) => (
                            <Link
                                key={path}
                                to={path}
                                onClick={() => setMenuOpen(false)}
                                className={clsx(
                                    'flex items-center gap-4 p-4 rounded-2xl text-lg font-bold transition-all',
                                    location.pathname === path
                                        ? 'bg-indigo-50 text-indigo-600'
                                        : 'text-slate-600 active:bg-slate-100'
                                )}
                            >
                                <Icon size={24} />
                                {label}
                            </Link>
                        ))}
                    </div>
                </div>
            )}

            {/* Main Layout Area */}
            <main className="flex-1 w-full max-w-7xl mx-auto flex flex-col items-center overflow-x-hidden">
                <div className="w-full h-full">
                    <Outlet />
                </div>
            </main>
        </div>
    );
}
