import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import { Calendar, FileText, MessageSquare, ChevronRight, Clock, Bell, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import clsx from 'clsx';

export default function Home() {
    const { user } = useAuthStore();
    const [loading, setLoading] = useState(true);
    const [exams, setExams] = useState([]);
    const [announcements, setAnnouncements] = useState([]);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [examRes, annRes] = await Promise.all([
                    api.get('/cb/exams'),
                    api.get('/cb/announcements')
                ]);
                setExams(examRes.data.exams.slice(0, 2));
                setAnnouncements(annRes.data.announcements.slice(0, 2));
            } catch (err) {
                console.error(err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, []);

    return (
        <div className="flex flex-col items-center w-full py-12 px-4 md:py-20 animate-fade-in-up">

            {/* Bento Layout Container */}
            <div className="max-w-6xl w-full grid grid-cols-1 md:grid-cols-4 md:grid-rows-2 gap-6">

                {/* Hero Section - Bento Main Span */}
                <div className="md:col-span-4 lg:col-span-2 lg:row-span-1 flex flex-col justify-center px-4 py-8 md:py-12">
                    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400 text-sm font-bold w-fit mb-6">
                        <Sparkles size={14} />
                        <span>Smart Class Management</span>
                    </div>
                    <h1 className="text-4xl md:text-5xl font-black text-slate-900 dark:text-white leading-[1.1] mb-6">
                        무엇을 <br />도와드릴까요?
                    </h1>
                    <p className="text-slate-500 dark:text-slate-400 text-lg font-medium leading-relaxed max-w-md">
                        우리반의 모든 정보와 학습 자료를 <br />한 곳에서 쾌적하게 관리하세요.
                    </p>
                </div>

                {/* Feature 1: Calendar */}
                <Link to="/calendar" className="md:col-span-2 lg:col-span-1 group apple-card p-8 flex flex-col justify-between hover:scale-[1.02] active:scale-[0.98]">
                    <div className="w-14 h-14 bg-indigo-50 dark:bg-indigo-950/50 text-indigo-600 dark:text-indigo-400 rounded-2xl flex items-center justify-center mb-10 group-hover:bg-indigo-600 group-hover:text-white transition-all duration-300">
                        <Calendar size={28} />
                    </div>
                    <div>
                        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-2">학사 캘린더</h2>
                        <p className="text-slate-500 dark:text-slate-400 text-sm font-medium">중요한 학급 일정을 확인하세요</p>
                    </div>
                </Link>

                {/* Feature 2: Materials */}
                <Link to="/materials" className="md:col-span-2 lg:col-span-1 group apple-card p-8 flex flex-col justify-between hover:scale-[1.02] active:scale-[0.98]">
                    <div className="w-14 h-14 bg-blue-50 dark:bg-blue-950/50 text-blue-600 dark:text-blue-400 rounded-2xl flex items-center justify-center mb-10 group-hover:bg-blue-600 group-hover:text-white transition-all duration-300">
                        <FileText size={28} />
                    </div>
                    <div>
                        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-2">교과 자료실</h2>
                        <p className="text-slate-500 dark:text-slate-400 text-sm font-medium">학습 유인물을 다운로드하세요</p>
                    </div>
                </Link>

                {/* Status: D-Day Widget */}
                <div className="md:col-span-2 apple-card p-8 flex flex-col justify-between group overflow-hidden relative">
                    <div className="flex items-center justify-between mb-8">
                        <div className="flex items-center gap-3">
                            <div className="p-3 bg-rose-50 dark:bg-rose-950/50 text-rose-600 dark:text-rose-400 rounded-xl">
                                <Clock size={22} />
                            </div>
                            <h3 className="font-bold text-slate-800 dark:text-slate-200">다가오는 시험</h3>
                        </div>
                        <ChevronRight size={20} className="text-slate-300 dark:text-slate-600" />
                    </div>
                    <div className="space-y-4 z-10 relative">
                        {exams.length > 0 ? (
                            exams.map(exam => (
                                <div key={exam.id} className="flex items-center justify-between">
                                    <span className="font-bold text-slate-700 dark:text-slate-300">{exam.exam_type}</span>
                                    <span className="text-2xl font-black text-rose-600 dark:text-rose-500 tracking-tight">D-{exam.d_day}</span>
                                </div>
                            ))
                        ) : (
                            <p className="text-slate-400 dark:text-slate-500 font-medium py-2">예정된 시험이 없습니다.</p>
                        )}
                    </div>
                    <div className="absolute -right-6 -bottom-6 w-32 h-32 bg-rose-50/50 dark:bg-rose-900/20 rounded-full blur-3xl group-hover:bg-rose-100 dark:group-hover:bg-rose-900/30 transition-colors"></div>
                </div>

                {/* Status: Announcements Widget */}
                <div className="md:col-span-2 lg:col-span-1 apple-card p-8 flex flex-col">
                    <div className="flex items-center gap-3 mb-8">
                        <div className="p-3 bg-amber-50 dark:bg-amber-950/50 text-amber-600 dark:text-amber-400 rounded-xl">
                            <Bell size={22} />
                        </div>
                        <h3 className="font-bold text-slate-800 dark:text-slate-200">최근 공지</h3>
                    </div>
                    <div className="space-y-4 flex-1">
                        {announcements.length > 0 ? (
                            announcements.map(ann => (
                                <div key={ann.id} className="border-l-2 border-amber-200 dark:border-amber-800 pl-4 py-1">
                                    <p className="text-slate-800 dark:text-slate-200 font-bold text-sm truncate">{ann.title}</p>
                                    <p className="text-slate-400 dark:text-slate-500 text-xs mt-1">{ann.created_at.split('T')[0]}</p>
                                </div>
                            ))
                        ) : (
                            <p className="text-slate-400 dark:text-slate-500 font-medium">새로운 공지가 없습니다.</p>
                        )}
                    </div>
                </div>

                {/* Feature 3: Suggestions */}
                <Link to="/suggestions" className="md:col-span-2 lg:col-span-1 group apple-card p-8 flex flex-col justify-between !bg-indigo-600 text-white border-none hover:shadow-indigo-500/20 hover:scale-[1.02] active:scale-[0.98]">
                    <div className="flex justify-between items-start">
                        <div className="w-12 h-12 bg-white/20 backdrop-blur rounded-xl flex items-center justify-center">
                            <MessageSquare size={24} />
                        </div>
                        <span className="text-[10px] uppercase font-black tracking-widest text-white/60">Anonymous</span>
                    </div>
                    <div>
                        <h2 className="text-2xl font-bold mb-2">익명 건의함</h2>
                        <p className="text-white/70 text-sm font-medium">우리반을 위한 소중한 의견을 들려주세요</p>
                    </div>
                </Link>

            </div>
        </div>
    );
}
