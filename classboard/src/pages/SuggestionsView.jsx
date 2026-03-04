import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import { Send, CheckCircle2, Search, Trash2, HelpCircle } from 'lucide-react';
import clsx from 'clsx';
import { format } from 'date-fns';

const statusMap = {
    'pending': { label: '대기중', color: 'bg-amber-100 text-amber-700 ring-amber-200 border-amber-300', icon: '⏳' },
    'reviewing': { label: '검토중', color: 'bg-blue-100 text-blue-700 ring-blue-200 border-blue-300', icon: '🔍' },
    'done': { label: '처리완료', color: 'bg-emerald-100 text-emerald-700 ring-emerald-200 border-emerald-300', icon: '✅' },
};

export default function SuggestionsView() {
    const { user } = useAuthStore();
    const [content, setContent] = useState('');
    const [suggestions, setSuggestions] = useState([]);
    const [submitted, setSubmitted] = useState(false);
    const [loading, setLoading] = useState(false);

    // 일반 학생은 작성만, 관리자는 목록까지 봄
    const fetchSuggestions = async () => {
        if (user?.role !== 'admin') return;
        try {
            const res = await api.get('/cb/suggestions');
            setSuggestions(res.data.suggestions);
        } catch (err) {
            console.error(err);
        }
    };

    useEffect(() => {
        fetchSuggestions();
    }, [user]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!content.trim()) return;
        setLoading(true);
        try {
            await api.post('/cb/suggestions', { content });
            setContent('');
            setSubmitted(true);
            setTimeout(() => setSubmitted(false), 3000);
            if (user?.role === 'admin') fetchSuggestions();
        } catch (err) {
            alert('건의 등록 실패');
        } finally {
            setLoading(false);
        }
    };

    const updateStatus = async (id, newStatus) => {
        try {
            await api.put(`/cb/suggestions/${id}/status`, { status: newStatus });
            fetchSuggestions();
        } catch (err) {
            alert('상태 변경 실패');
        }
    };

    const handleDelete = async (id) => {
        if (!window.confirm('삭제하시겠습니까?')) return;
        try {
            await api.delete(`/cb/suggestions/${id}`);
            fetchSuggestions();
        } catch (err) {
            alert('삭제 실패');
        }
    };

    return (
        <div className="flex flex-col gap-8 animate-fade-in-up">
            <div className="text-center md:text-left mb-6">
                <h1 className="text-3xl font-extrabold text-slate-800 dark:text-slate-100 flex items-center justify-center md:justify-start gap-3 mb-2">
                    📮 익명 건의함
                </h1>
                <p className="text-slate-500 font-medium">학교나 학급 운영에 바라는 점을 편하게 남겨주세요. 철저히 익명으로 보장됩니다!</p>
            </div>

            <div className="glass p-6 sm:p-8 rounded-3xl shadow-xl bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-800 relative overflow-hidden flex flex-col items-center">
                {/* Decorative background circle */}
                <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 blur-3xl rounded-full pointer-events-none"></div>

                {submitted ? (
                    <div className="flex flex-col items-center justify-center p-12 text-center animate-fade-in-up w-full">
                        <div className="w-20 h-20 bg-emerald-100 dark:bg-emerald-900/50 text-emerald-600 rounded-full flex items-center justify-center mb-6 shadow-xl shadow-emerald-500/20">
                            <CheckCircle2 size={40} />
                        </div>
                        <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100 mb-2">소중한 건의 감사합니다!</h2>
                        <p className="text-slate-500">학생회에서 꼼꼼히 검토 후 답변/반영하겠습니다.</p>
                    </div>
                ) : (
                    <form onSubmit={handleSubmit} className="w-full relative z-10 flex flex-col">
                        <label className="text-sm font-bold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
                            <HelpCircle size={16} /> 건의 내용 (익명 보장)
                        </label>
                        <textarea
                            required
                            rows={6}
                            value={content}
                            onChange={e => setContent(e.target.value)}
                            placeholder="예: 체육대회 종목에 배드민턴을 추가해주시면 좋겠습니다!"
                            className="w-full p-4 rounded-2xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:ring-4 focus:ring-blue-500/20 focus:border-blue-500 transition-all resize-none shadow-inner"
                        ></textarea>

                        <p className="text-xs text-slate-400 mt-3 flex items-center gap-1 font-medium px-2">
                            * 작성자 이름이나 IP 등 어떠한 정보도 저장되지 않습니다.
                        </p>

                        <button
                            type="submit" disabled={loading}
                            className="mt-6 self-end bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50 text-white font-bold py-3.5 px-8 rounded-xl shadow-lg shadow-blue-500/30 hover:shadow-blue-500/50 transition-all flex items-center gap-2 transform hover:-translate-y-0.5 active:translate-y-0"
                        >
                            {loading ? '전송 중...' : <><Send size={18} /> 익명 전송</>}
                        </button>
                    </form>
                )}
            </div>

            {user?.role === 'admin' && (
                <div className="mt-8">
                    <h2 className="text-2xl font-bold mb-6 text-slate-800 dark:text-slate-100 flex items-center gap-2">
                        <Search size={24} className="text-blue-600" /> 접수된 건의 사항
                        <span className="bg-blue-100 text-blue-700 text-sm py-0.5 px-2.5 rounded-full ml-2">{suggestions.length}건</span>
                    </h2>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                        {suggestions.length === 0 ? (
                            <div className="col-span-full text-center py-10 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-dashed border-slate-300 dark:border-slate-700 text-slate-500">
                                접수된 건의가 없습니다.
                            </div>
                        ) : (
                            suggestions.map(sug => {
                                const status = statusMap[sug.status];
                                return (
                                    <div key={sug.id} className="glass bg-white dark:bg-slate-800 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 flex flex-col relative group hover:shadow-lg transition">
                                        <button onClick={() => handleDelete(sug.id)} className="absolute top-4 right-4 text-slate-300 hover:text-rose-500 opacity-0 group-hover:opacity-100 transition p-1 bg-white/50 dark:bg-slate-800/50 rounded-lg">
                                            <Trash2 size={16} />
                                        </button>
                                        <p className="text-slate-700 dark:text-slate-200 mb-6 flex-1 whitespace-pre-wrap leading-relaxed">
                                            {sug.content}
                                        </p>
                                        <div className="flex items-center justify-between border-t border-slate-100 dark:border-slate-700 pt-4 mt-auto">
                                            <span className="text-xs font-semibold text-slate-400">
                                                {format(new Date(sug.created_at), 'MM.dd HH:mm')}
                                            </span>
                                            <select
                                                value={sug.status}
                                                onChange={(e) => updateStatus(sug.id, e.target.value)}
                                                className={clsx(
                                                    "appearance-none text-xs font-bold px-3 py-1.5 rounded-full outline-none ring-2 border",
                                                    status.color
                                                )}
                                                style={{ backgroundImage: 'none' }}
                                            >
                                                {Object.entries(statusMap).map(([key, info]) => (
                                                    <option key={key} value={key} className="bg-white text-slate-800">{info.icon} {info.label}</option>
                                                ))}
                                            </select>
                                        </div>
                                    </div>
                                );
                            })
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
