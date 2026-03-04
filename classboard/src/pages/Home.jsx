import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import { Calendar, FileText, MessageSquare, ChevronRight, Activity, Clock, Bell } from 'lucide-react';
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
        <div className="flex flex-col items-center w-full min-h-[80vh] text-white py-12 px-4 animate-fade-in-up">

            {/* Hero Section */}
            <div className="text-center mb-16 space-y-6">
                <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight">
                    무엇을 도와드릴까요?
                </h1>
                <p className="text-slate-400 text-lg md:text-xl font-medium max-w-2xl mx-auto leading-relaxed">
                    우리반의 모든 정보와 자료를 한 곳에서 관리하세요.<br className="hidden sm:block" />
                    스마트한 학교 생활을 위한 첫 번째 공간.
                </p>
            </div>

            {/* Feature Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-6xl">

                {/* Card 1: Calendar */}
                <Link to="/calendar" className="group">
                    <div className="h-full glass bg-slate-900/60 hover:bg-slate-800/80 p-8 rounded-[2rem] border border-slate-700/50 transition-all duration-300 transform hover:-translate-y-2 hover:shadow-2xl hover:shadow-blue-500/10 flex flex-col items-center text-center">
                        <div className="w-14 h-14 bg-blue-500/10 text-blue-400 rounded-2xl flex items-center justify-center mb-6 ring-1 ring-blue-500/20 group-hover:scale-110 group-hover:bg-blue-500/20 transition-all">
                            <Calendar size={32} />
                        </div>
                        <h2 className="text-2xl font-bold mb-3">학사 캘린더</h2>
                        <p className="text-slate-400 text-sm leading-relaxed mb-6">
                            수행평가, 시험 일정, 학급 행사 등<br />
                            모든 중요 일정을 한눈에 확인합니다.
                        </p>
                        <div className="mt-auto flex items-center gap-1 text-blue-400 font-bold text-sm opacity-0 group-hover:opacity-100 transition-opacity">
                            이동하기 <ChevronRight size={16} />
                        </div>
                    </div>
                </Link>

                {/* Card 2: Materials */}
                <Link to="/materials" className="group">
                    <div className="h-full glass bg-slate-900/60 hover:bg-slate-800/80 p-8 rounded-[2rem] border border-slate-700/50 transition-all duration-300 transform hover:-translate-y-2 hover:shadow-2xl hover:shadow-indigo-500/10 flex flex-col items-center text-center">
                        <div className="w-14 h-14 bg-indigo-500/10 text-indigo-400 rounded-2xl flex items-center justify-center mb-6 ring-1 ring-indigo-500/20 group-hover:scale-110 group-hover:bg-indigo-500/20 transition-all">
                            <FileText size={32} />
                        </div>
                        <h2 className="text-2xl font-bold mb-3">교과 자료실</h2>
                        <p className="text-slate-400 text-sm leading-relaxed mb-6">
                            과목별 학습 자료와 유인물을<br />
                            언제 어디서나 다운로드 할 수 있습니다.
                        </p>
                        <div className="mt-auto flex items-center gap-1 text-indigo-400 font-bold text-sm opacity-0 group-hover:opacity-100 transition-opacity">
                            이동하기 <ChevronRight size={16} />
                        </div>
                    </div>
                </Link>

                {/* Card 3: Suggestions */}
                <Link to="/suggestions" className="group">
                    <div className="h-full glass bg-slate-900/60 hover:bg-slate-800/80 p-8 rounded-[2rem] border border-slate-700/50 transition-all duration-300 transform hover:-translate-y-2 hover:shadow-2xl hover:shadow-emerald-500/10 flex flex-col items-center text-center">
                        <div className="w-14 h-14 bg-emerald-500/10 text-emerald-400 rounded-2xl flex items-center justify-center mb-6 ring-1 ring-emerald-500/20 group-hover:scale-110 group-hover:bg-emerald-500/20 transition-all">
                            <MessageSquare size={32} />
                        </div>
                        <h2 className="text-2xl font-bold mb-3">익명 건의함</h2>
                        <p className="text-slate-400 text-sm leading-relaxed mb-6">
                            비밀이 보장되는 익명 채널을 통해<br />
                            학급을 위한 소중한 의견을 보냅니다.
                        </p>
                        <div className="mt-auto flex items-center gap-1 text-emerald-400 font-bold text-sm opacity-0 group-hover:opacity-100 transition-opacity">
                            이동하기 <ChevronRight size={16} />
                        </div>
                    </div>
                </Link>

            </div>

            {/* Bottom Status Grid (D-Day & Priority) */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 w-full max-w-4xl mt-16 scale-95 opacity-90">
                {/* D-Day Preview */}
                <div className="glass bg-slate-900/40 p-5 rounded-2xl border border-slate-800 flex items-center gap-4">
                    <div className="p-2 bg-rose-500/20 text-rose-500 rounded-lg">
                        <Clock size={20} />
                    </div>
                    <div className="flex-1 truncate">
                        <span className="text-xs text-slate-500 font-bold uppercase tracking-wider">가까운 시험</span>
                        <p className="text-[15px] font-bold text-slate-200">
                            {exams[0]?.exam_type || '예정된 시험 없음'}
                        </p>
                    </div>
                    {exams[0] && (
                        <span className="text-xl font-black text-rose-500">D-{exams[0].d_day}</span>
                    )}
                </div>

                {/* Announcement Preview */}
                <div className="glass bg-slate-900/40 p-5 rounded-2xl border border-slate-800 flex items-center gap-4">
                    <div className="p-2 bg-amber-500/20 text-amber-500 rounded-lg">
                        <Bell size={20} />
                    </div>
                    <div className="flex-1 truncate">
                        <span className="text-xs text-slate-500 font-bold uppercase tracking-wider">주요 공지</span>
                        <p className="text-[15px] font-bold text-slate-200 truncate">
                            {announcements[0]?.title || '공지사항이 없습니다'}
                        </p>
                    </div>
                    <Link to="/calendar" className="p-1.5 hover:bg-slate-800 rounded-lg text-slate-500 transition-colors">
                        <ChevronRight size={20} />
                    </Link>
                </div>
            </div>
        </div>
    );
}
