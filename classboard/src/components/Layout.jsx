import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { LogOut, Calendar, Home, FileText, MessageSquare, Menu, User, Settings } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import clsx from 'clsx';
import { useState } from 'react';

const navItems = [
    { path: '/', label: '홈', icon: Home },
    { path: '/calendar', label: '캘린더', icon: Calendar },
    { path: '/materials', label: '자료실', icon: FileText },
    { path: '/suggestions', label: '건의함', icon: MessageSquare },
];

export default function Layout() {
    const { user, logout } = useAuthStore();
    const navigate = useNavigate();
    const location = useLocation();
    const [menuOpen, setMenuOpen] = useState(false);

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-gray-50 flex flex-col text-slate-800">
            {/* Header */}
            <nav className="glass sticky top-0 z-50 flex items-center justify-between px-6 py-4 dark:bg-slate-900/80 dark:text-slate-100">
                <div className="flex items-center gap-4">
                    <button
                        className="md:hidden p-2 rounded-md hover:bg-slate-200 dark:hover:bg-slate-700"
                        onClick={() => setMenuOpen(!menuOpen)}
                    >
                        <Menu size={24} />
                    </button>
                    <Link to="/" className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                        ClassBoard
                    </Link>
                </div>

                {/* Desktop Nav */}
                <div className="hidden md:flex items-center gap-6">
                    {navItems.map(({ path, label, icon: Icon }) => (
                        <Link
                            key={path}
                            to={path}
                            className={clsx(
                                'flex items-center gap-2 px-3 py-2 rounded-lg transition-colors font-medium',
                                location.pathname === path
                                    ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300'
                                    : 'hover:bg-slate-100 text-slate-600 dark:text-slate-300 dark:hover:bg-slate-800'
                            )}
                        >
                            <Icon size={18} />
                            <span>{label}</span>
                        </Link>
                    ))}
                </div>

                <div className="flex items-center gap-4">
                    <div className="hidden md:flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300 font-medium">
                        <User size={16} />
                        {user?.name || '학생'}
                        {user?.role === 'admin' && <span className="px-2 py-0.5 ml-2 bg-rose-100 text-rose-700 rounded-full text-xs font-bold">Admin</span>}
                    </div>
                    <button
                        onClick={handleLogout}
                        className="p-2 rounded-full hover:bg-slate-200 text-slate-500 hover:text-rose-600 dark:hover:bg-slate-700 transition flex gap-2 items-center text-sm font-semibold"
                        title="로그아웃"
                    >
                        <LogOut size={18} />
                        <span className="hidden sm:inline">로그아웃</span>
                    </button>
                </div>
            </nav>

            {/* Mobile Menu Dropdown */}
            {menuOpen && (
                <div className="md:hidden absolute w-full top-[72px] z-40 glass dark:bg-slate-900 shadow-xl border-t border-slate-200 dark:border-slate-800">
                    <div className="flex flex-col p-4 gap-2">
                        {navItems.map(({ path, label, icon: Icon }) => (
                            <Link
                                key={path}
                                to={path}
                                onClick={() => setMenuOpen(false)}
                                className={clsx(
                                    'flex items-center gap-3 px-4 py-3 rounded-lg font-medium',
                                    location.pathname === path
                                        ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300'
                                        : 'text-slate-700 dark:text-slate-300'
                                )}
                            >
                                <Icon size={20} />
                                {label}
                            </Link>
                        ))}
                    </div>
                </div>
            )}

            {/* Main Layout Area */}
            <main className="flex-1 w-full max-w-7xl mx-auto p-4 sm:p-6 lg:p-8 flex flex-col items-center">
                {/* All child routes render here */}
                <div className="w-full h-full max-w-5xl animate-fade-in-up">
                    <Outlet />
                </div>
            </main>
        </div>
    );
}
