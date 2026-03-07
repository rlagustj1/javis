import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { LogOut, Calendar, Home, FileText, MessageSquare, Menu, User, Sparkles } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import clsx from 'clsx';
import { useState } from 'react';

const navItems = [
    { path: '/', label: '홈', icon: Home },
    { path: '/calendar', label: '학사일정', icon: Calendar },
    { path: '/materials', label: '자료실', icon: FileText },
    // { label: '익명 건의함', path: '/suggestions', icon: MessageSquare }, // 삭제
    { label: '수업 기록', path: '/records', icon: MessageSquare },
];

export default function Layout() {
    const { user, logout } = useAuthStore();
    const navigate = useNavigate();
    const location = useLocation();
    const [menuOpen, setMenuOpen] = useState(false);

    // Dark mode is default, removing toggle logic
    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-[var(--bg-main)] flex flex-col text-[var(--text-main)]">
            {/* Header */}
            <nav className="sticky top-0 z-50 bg-[var(--nav-bg)] backdrop-blur-md border-b border-slate-800/60 px-6 py-4 flex items-center justify-between">
                <div className="flex items-center gap-6">
                    <button
                        className="md:hidden p-2 rounded-xl hover:bg-slate-800 transition-colors"
                        onClick={() => setMenuOpen(!menuOpen)}
                    >
                        <Menu size={24} className="text-slate-400" />
                    </button>
                    <Link to="/" className="flex items-center gap-2 group">
                        <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white shadow-lg shadow-indigo-500/20 group-hover:rotate-6 transition-transform">
                            <Sparkles size={18} />
                        </div>
                        <span className="text-xl font-black text-white tracking-tight">
                            ClassBoard
                        </span>
                    </Link>
                </div>

                {/* Desktop Nav */}
                <div className="hidden md:flex items-center gap-1 bg-slate-800/50 p-1 rounded-2xl border border-slate-700/40">
                    {navItems.map(({ path, label, icon: Icon }) => {
                        const active = location.pathname === path;
                        return (
                            <Link
                                key={path}
                                to={path}
                                className={clsx(
                                    'flex items-center gap-2 px-5 py-2.5 rounded-xl transition-all duration-300 text-sm font-bold',
                                    active
                                        ? 'bg-slate-700 text-indigo-400 shadow-sm shadow-black/5'
                                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                                )}
                            >
                                <Icon size={16} />
                                <span>{label}</span>
                            </Link>
                        );
                    })}
                </div>

                <div className="flex items-center gap-3">
                    {user ? (
                        <div className="flex items-center gap-2">
                            <div className="hidden sm:flex flex-col items-end mr-1 text-right">
                                <span className="text-xs font-bold text-slate-200">{user.name}</span>
                                <span className="text-[10px] text-slate-500 font-bold uppercase tracking-tighter">
                                    {user.role === 'admin' ? 'Administrator' : 'Student'}
                                </span>
                            </div>
                            <button
                                onClick={handleLogout}
                                className="p-2.5 rounded-xl bg-slate-800 text-slate-400 hover:text-rose-400 hover:bg-rose-950/30 transition-all border border-transparent hover:border-rose-900/50"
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
                <div className="md:hidden fixed inset-0 z-40 bg-slate-900/95 backdrop-blur-md pt-24 px-6 animate-fade-in-up">
                    <div className="flex flex-col gap-4">
                        {navItems.map(({ path, label, icon: Icon }) => (
                            <Link
                                key={path}
                                to={path}
                                onClick={() => setMenuOpen(false)}
                                className={clsx(
                                    'flex items-center gap-4 p-4 rounded-2xl text-lg font-bold transition-all',
                                    location.pathname === path
                                        ? 'bg-indigo-900/50 text-indigo-400'
                                        : 'text-slate-400 active:bg-slate-800'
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
