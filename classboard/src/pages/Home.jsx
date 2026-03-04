import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import { differenceInDays, parseISO, isValid } from 'date-fns';
import { Calendar, Bell, ChevronRight, Activity, Clock } from 'lucide-react';
import clsx from 'clsx';
import { Link } from 'react-router-dom';

export default function Home() {
    const { user } = useAuthStore();
    const [announcements, setAnnouncements] = useState([]);
    const [exams, setExams] = useState([]);
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [annRes, examRes, eventRes] = await Promise.all([
                    api.get('/cb/announcements'),
                    api.get('/cb/exams'),
                    api.get('/cb/events')
                ]);
                setAnnouncements(annRes.data.announcements.slice(0, 3));
                setExams(examRes.data.exams);

                // 오늘 이후 일정 중 가장 빠른 3개
                const today = new Date();
                const upcoming = eventRes.data.events
                    .filter(e => new Date(e.start_date) >= today)
                    .sort((a, b) => new Date(a.start_date) - new Date(b.start_date))
                    .slice(0, 3);
                setEvents(upcoming);
            } catch (err) {
                console.error('Failed to fetch dashboard data', err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, []);

    if (loading) return <div className="flex justify-center p-20"><Activity className="animate-spin text-blue-500" size={32} /></div>;

    return (
        <div className="flex flex-col gap-6 animate-fade-in-up">

            {/* Welcome Banner */}
            <div className="glass p-8 rounded-2xl bg-gradient-to-br from-indigo-500 text-white shadow-xl relative overflow-hidden group">
                <div className="absolute top-0 right-0 w-64 h-64 bg-white/20 blur-3xl rounded-full transform translate-x-1/2 -translate-y-1/2"></div>
                <div className="relative z-10 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                    <div>
                        <h1 className="text-3xl font-extrabold mb-2 text-white">반갑습니다, {user?.name}님! 👋</h1>
                        <p className="text-indigo-100 font-medium opacity-90 text-lg">
                            오늘도 활기찬 하루 보내세요.
                        </p>
                    </div>
                    <div className="hidden sm:block text-5xl opacity-80 group-hover:scale-110 transition-transform duration-500">
                        ☀️
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                {/* Exams D-Day Widget */}
                <div className="glass p-6 rounded-2xl flex flex-col shadow-md hover:shadow-lg transition-shadow bg-white dark:bg-slate-800">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-2.5 bg-rose-100 text-rose-600 rounded-xl">
                            <Clock size={24} />
                        </div>
                        <h2 className="text-xl font-bold text-slate-800 dark:text-slate-100">시험 D-Day</h2>
                    </div>

                    <div className="flex flex-col gap-4">
                        {exams.length === 0 ? (
                            <p className="text-slate-500 dark:text-slate-400 text-center py-6 bg-slate-50 dark:bg-slate-900 rounded-xl border border-dashed border-slate-200 dark:border-slate-700">예정된 시험이 없습니다.</p>
                        ) : (
                            exams.map(exam => (
                                <div key={exam.id} className="flex justify-between items-center bg-slate-50 dark:bg-slate-900 p-4 rounded-xl border border-slate-100 dark:border-slate-700/50 hover:border-blue-200 dark:hover:border-blue-800 transition-colors group">
                                    <div>
                                        <span className="font-semibold text-slate-800 dark:text-slate-200 block">{exam.exam_type}</span>
                                        <span className="text-sm text-slate-500 dark:text-slate-400 mt-1 block">{exam.exam_date}</span>
                                    </div>
                                    <div className="flex flex-col items-end">
                                        <span className={clsx(
                                            "text-2xl font-black",
                                            exam.d_day < 0 ? "text-slate-400" :
                                                exam.d_day <= 7 ? "text-rose-600 dark:text-rose-500" : "text-blue-600 dark:text-blue-400"
                                        )}>
                                            {exam.d_day < 0 ? `D+${Math.abs(exam.d_day)}` : exam.d_day === 0 ? "D-Day" : `D-${exam.d_day}`}
                                        </span>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                {/* Announcements Widget */}
                <div className="glass p-6 rounded-2xl flex flex-col shadow-md hover:shadow-lg transition-shadow bg-white dark:bg-slate-800">
                    <div className="flex items-center justify-between mb-6">
                        <div className="flex items-center gap-3">
                            <div className="p-2.5 bg-blue-100 text-blue-600 rounded-xl">
                                <Bell size={24} />
                            </div>
                            <h2 className="text-xl font-bold text-slate-800 dark:text-slate-100">최근 공지사항</h2>
                        </div>
                    </div>

                    <div className="flex flex-col gap-3">
                        {announcements.length === 0 ? (
                            <p className="text-slate-500 dark:text-slate-400 text-center py-6 bg-slate-50 dark:bg-slate-900 rounded-xl border border-dashed border-slate-200 dark:border-slate-700">새로운 공지가 없습니다.</p>
                        ) : (
                            announcements.map(ann => (
                                <div key={ann.id} className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border-l-[3px] border border-slate-100 dark:border-slate-700/50 hover:bg-slate-100 dark:hover:bg-slate-800/80 transition-colors cursor-pointer" style={{ borderLeftColor: ann.priority === 'urgent' ? '#EF4444' : '#3B82F6' }}>
                                    <div className="flex items-center gap-2 mb-1">
                                        {ann.priority === 'urgent' && <span className="bg-rose-100 text-rose-700 text-xs px-2 py-0.5 rounded font-bold uppercase tracking-wide">Urgent</span>}
                                        <h3 className="font-bold text-slate-800 dark:text-slate-200 line-clamp-1">{ann.title}</h3>
                                    </div>
                                    <p className="text-slate-500 dark:text-slate-400 text-sm line-clamp-2 mt-2 leading-relaxed">{ann.content}</p>
                                </div>
                            ))
                        )}
                    </div>
                </div>

            </div>

            {/* Upcoming Events */}
            <div className="glass p-6 rounded-2xl flex flex-col shadow-md hover:shadow-lg transition-shadow bg-white dark:bg-slate-800">
                <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-3">
                        <div className="p-2.5 bg-emerald-100 text-emerald-600 rounded-xl">
                            <Calendar size={24} />
                        </div>
                        <h2 className="text-xl font-bold text-slate-800 dark:text-slate-100">다가오는 일정</h2>
                    </div>
                    <Link to="/calendar" className="text-sm font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1 bg-blue-50 px-3 py-1.5 rounded-lg transition-colors">
                        전체보기 <ChevronRight size={16} />
                    </Link>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    {events.length === 0 ? (
                        <div className="col-span-3 text-slate-500 dark:text-slate-400 text-center py-8 bg-slate-50 dark:bg-slate-900 rounded-xl border border-dashed border-slate-200 dark:border-slate-700">다가오는 일정이 없습니다.</div>
                    ) : (
                        events.map(event => (
                            <div key={event.id} className="p-5 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-700/50 hover:border-emerald-200 hover:-translate-y-1 transition-all shadow-sm">
                                <span className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider block mb-2">{event.category}</span>
                                <h3 className="font-bold text-slate-800 dark:text-slate-200 mb-2 truncate">{event.title}</h3>
                                <div className="font-medium text-blue-600 dark:text-blue-400 text-sm bg-blue-50 dark:bg-slate-800 inline-block px-2.5 py-1 rounded-md">
                                    {event.start_date} {event.end_date && `~ ${event.end_date}`}
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>
        </div>
    );
}
