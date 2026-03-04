import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import FullCalendar from '@fullcalendar/react';
import dayGridPlugin from '@fullcalendar/daygrid';
import interactionPlugin from '@fullcalendar/interaction';
import { Plus, X } from 'lucide-react';
import clsx from 'clsx';

const categoryColors = {
    '학사일정': '#3B82F6', // blue
    '수행평가': '#F59E0B', // amber
    '시험일정': '#EF4444', // red
    '보고서마감': '#8B5CF6', // purple
    '기타': '#6B7280' // gray
};

export default function CalendarView() {
    const { user } = useAuthStore();
    const [events, setEvents] = useState([]);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [formData, setFormData] = useState({ title: '', description: '', category: '기타', start_date: '', end_date: '' });

    const fetchEvents = async () => {
        try {
            const res = await api.get('/cb/events');
            const formatted = res.data.events.map(e => ({
                id: e.id,
                title: `[${e.category}] ${e.title}`,
                start: e.start_date,
                end: e.end_date ? new Date(new Date(e.end_date).getTime() + 86400000).toISOString().split('T')[0] : null, // exclusive end
                backgroundColor: categoryColors[e.category] || categoryColors['기타'],
                borderColor: categoryColors[e.category] || categoryColors['기타'],
                extendedProps: e
            }));
            setEvents(formatted);
        } catch (err) {
            console.error(err);
        }
    };

    useEffect(() => {
        fetchEvents();
    }, []);

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            if (formData.id) {
                await api.put(`/cb/events/${formData.id}`, formData);
            } else {
                await api.post('/cb/events', formData);
            }
            setIsModalOpen(false);
            setFormData({ title: '', description: '', category: '기타', start_date: '', end_date: '' });
            fetchEvents();
        } catch (err) {
            alert('저장 실패!');
        }
    };

    const handleEventClick = async (info) => {
        const props = info.event.extendedProps;
        if (user?.role === 'admin') {
            if (window.confirm(`'${props.title}' 일정을 수정하시겠습니까?\n[확인] 수정 / [취소] 삭제 여부 묻기`)) {
                setFormData({ ...props });
                setIsModalOpen(true);
            } else if (window.confirm('일정을 삭제하시겠습니까?')) {
                await api.delete(`/cb/events/${props.id}`);
                fetchEvents();
            }
        } else {
            alert(`${props.title}\n\n${props.description || '설명 없음'}\n\n기간: ${props.start_date} ~ ${props.end_date || ''}`);
        }
    };

    return (
        <div className="glass bg-white dark:bg-slate-900 p-6 rounded-2xl shadow-xl border border-slate-100 dark:border-slate-800 animate-fade-in-up">
            <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-extrabold text-slate-800 dark:text-slate-100 flex items-center gap-2">
                    <span className="text-blue-600">월간</span> 학사 일정
                </h2>
                {user?.role === 'admin' && (
                    <button
                        onClick={() => { setFormData({ title: '', description: '', category: '기타', start_date: new Date().toISOString().split('T')[0], end_date: '' }); setIsModalOpen(true); }}
                        className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 text-sm font-bold rounded-xl transition shadow-lg shadow-blue-500/30 flex items-center gap-2"
                    >
                        <Plus size={18} /> 새 일정
                    </button>
                )}
            </div>

            <div className="calendar-container overflow-x-auto rounded-xl">
                <div className="min-w-[800px]">
                    <FullCalendar
                        plugins={[dayGridPlugin, interactionPlugin]}
                        initialView="dayGridMonth"
                        events={events}
                        eventClick={handleEventClick}
                        height="auto"
                        headerToolbar={{
                            left: 'prev,next today',
                            center: 'title',
                            right: 'dayGridMonth'
                        }}
                        dayMaxEvents={3}
                        eventDisplay="block"
                    />
                </div>
            </div>

            {isModalOpen && (
                <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center z-[100] p-4">
                    <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 w-full max-w-lg shadow-2xl relative animate-fade-in-up">
                        <button onClick={() => setIsModalOpen(false)} className="absolute top-4 right-4 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200">
                            <X size={24} />
                        </button>
                        <h3 className="text-xl font-bold mb-6 text-slate-800 dark:text-slate-100">{formData.id ? '일정 수정' : '새 일정 추가'}</h3>

                        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
                            <div>
                                <label className="block text-sm font-semibold mb-1 text-slate-700 dark:text-slate-300">카테고리</label>
                                <select value={formData.category} onChange={e => setFormData({ ...formData, category: e.target.value })} className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500">
                                    {Object.keys(categoryColors).map(c => <option key={c} value={c}>{c}</option>)}
                                </select>
                            </div>
                            <div>
                                <label className="block text-sm font-semibold mb-1 text-slate-700 dark:text-slate-300">제목 *</label>
                                <input required type="text" value={formData.title} onChange={e => setFormData({ ...formData, title: e.target.value })} className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500" />
                            </div>
                            <div className="flex gap-4">
                                <div className="flex-1">
                                    <label className="block text-sm font-semibold mb-1 text-slate-700 dark:text-slate-300">시작일 *</label>
                                    <input required type="date" value={formData.start_date} onChange={e => setFormData({ ...formData, start_date: e.target.value })} className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500" />
                                </div>
                                <div className="flex-1">
                                    <label className="block text-sm font-semibold mb-1 text-slate-700 dark:text-slate-300">종료일</label>
                                    <input type="date" value={formData.end_date || ''} onChange={e => setFormData({ ...formData, end_date: e.target.value })} className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500" />
                                </div>
                            </div>
                            <div>
                                <label className="block text-sm font-semibold mb-1 text-slate-700 dark:text-slate-300">메모</label>
                                <textarea rows="3" value={formData.description} onChange={e => setFormData({ ...formData, description: e.target.value })} className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500 resize-none" />
                            </div>
                            <button type="submit" className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 mt-4 rounded-xl shadow-lg shadow-blue-500/30 transition">
                                저장하기
                            </button>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
