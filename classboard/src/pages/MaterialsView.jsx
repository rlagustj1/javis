import { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuthStore } from '../store/authStore';
import { FileDown, UploadCloud, Trash2, File as FileIcon, Search } from 'lucide-react';
import clsx from 'clsx';
import { format } from 'date-fns';

const SUBJECTS = ["수학", "영어", "물리", "생명과학", "국어", "사회", "기타"];

export default function MaterialsView() {
    const { user } = useAuthStore();
    const [materials, setMaterials] = useState([]);
    const [filterMode, setFilterMode] = useState('전체'); // subject filter
    const [file, setFile] = useState(null);
    const [uploadSubject, setUploadSubject] = useState('기타');
    const [uploading, setUploading] = useState(false);

    const fetchMaterials = async () => {
        try {
            const url = filterMode === '전체' ? '/cb/materials' : `/cb/materials?subject=${encodeURIComponent(filterMode)}`;
            const res = await api.get(url);
            setMaterials(res.data.materials);
        } catch (err) {
            console.error(err);
        }
    };

    useEffect(() => {
        fetchMaterials();
    }, [filterMode]);

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) return;
        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);
        formData.append('subject', uploadSubject);

        try {
            await api.post('/cb/materials/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            setFile(null);
            e.target.reset();
            fetchMaterials();
        } catch (err) {
            alert(err.response?.data?.detail || '업로드 실패');
        } finally {
            setUploading(false);
        }
    };

    const handleDelete = async (id) => {
        if (!window.confirm('정말 삭제하시겠습니까?')) return;
        try {
            await api.delete(`/cb/materials/${id}`);
            fetchMaterials();
        } catch (err) {
            alert('삭제 실패');
        }
    };

    const handleDownload = (id, fileName) => {
        const url = `${api.defaults.baseURL}/cb/materials/${id}/download`;
        const token = localStorage.getItem('cb_token');

        // Authorization 헤더를 포함하여 다운로드 받기 위해 fetch 사용
        fetch(url, { headers: token ? { Authorization: `Bearer ${token}` } : {} })
            .then(res => {
                if (!res.ok) throw new Error('Download failed');
                return res.blob();
            })
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                a.download = fileName;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
            })
            .catch(err => {
                console.error('Download error:', err);
                alert('다운로드에 실패했습니다.');
            });
    };

    return (
        <div className="flex flex-col gap-6 animate-fade-in-up">
            <div className="flex items-center justify-between">
                <h1 className="text-3xl font-extrabold text-slate-800 dark:text-slate-100 flex items-center gap-3">
                    📑 교과 자료실
                </h1>
            </div>

            {user?.role === 'admin' && (
                <div className="glass p-6 rounded-2xl shadow-md border border-blue-100 dark:border-blue-900/40 bg-blue-50/50 dark:bg-slate-800/80">
                    <h2 className="text-lg font-bold mb-4 text-slate-800 dark:text-slate-200 flex items-center gap-2">
                        <UploadCloud size={20} className="text-blue-500" /> 자료 업로드 (관리자 전용)
                    </h2>
                    <form onSubmit={handleUpload} className="flex flex-col sm:flex-row gap-4 items-end sm:items-center">
                        <div className="flex-1 w-full">
                            <label className="block text-sm font-semibold mb-1 text-slate-600 dark:text-slate-400">파일 선택</label>
                            <input
                                type="file" required
                                onChange={e => setFile(e.target.files[0])}
                                className="w-full text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-bold file:bg-blue-100 file:text-blue-700 hover:file:bg-blue-200"
                            />
                        </div>
                        <div className="w-full sm:w-48">
                            <label className="block text-sm font-semibold mb-1 text-slate-600 dark:text-slate-400">과목 분류</label>
                            <select
                                value={uploadSubject} onChange={e => setUploadSubject(e.target.value)}
                                className="w-full p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 dark:bg-slate-900 outline-none focus:border-blue-500"
                            >
                                {SUBJECTS.map(s => <option key={s} value={s}>{s}</option>)}
                            </select>
                        </div>
                        <button disabled={uploading} type="submit" className="w-full sm:w-auto mt-4 sm:mt-0 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white font-bold py-2.5 px-6 rounded-xl shadow-lg shadow-blue-500/30 transition whitespace-nowrap">
                            {uploading ? '업로드 중...' : '업로드'}
                        </button>
                    </form>
                </div>
            )}

            {/* Filter Tabs */}
            <div className="flex overflow-x-auto gap-2 pb-2 scrollbar-hide">
                {['전체', ...SUBJECTS].map(sub => (
                    <button
                        key={sub}
                        onClick={() => setFilterMode(sub)}
                        className={clsx(
                            "px-4 py-2 rounded-full text-sm font-bold whitespace-nowrap transition-all",
                            filterMode === sub
                                ? "bg-slate-800 text-white dark:bg-white dark:text-slate-900 shadow-md transform -translate-y-0.5"
                                : "glass bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700"
                        )}
                    >
                        {sub}
                    </button>
                ))}
            </div>

            {/* Grid List */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {materials.length === 0 ? (
                    <div className="col-span-full py-16 text-center text-slate-500 dark:text-slate-400 glass rounded-2xl border-dashed border-2 border-slate-200 dark:border-slate-700">해당 과목의 자료가 없습니다.</div>
                ) : (
                    materials.map(mat => (
                        <div key={mat.id} className="glass bg-white dark:bg-slate-800 p-5 rounded-2xl border border-slate-100 dark:border-slate-700 hover:border-blue-300 dark:hover:border-blue-600 transition-all hover:shadow-xl hover:-translate-y-1 group">
                            <div className="flex justify-between items-start mb-4">
                                <div className="p-3 bg-blue-50 dark:bg-indigo-900/30 rounded-xl text-blue-600 dark:text-indigo-400">
                                    <FileIcon size={28} />
                                </div>
                                {user?.role === 'admin' && (
                                    <button onClick={() => handleDelete(mat.id)} className="text-slate-400 hover:text-rose-500 p-1 rounded-md opacity-0 group-hover:opacity-100 transition-opacity">
                                        <Trash2 size={18} />
                                    </button>
                                )}
                            </div>

                            <span className="text-xs font-bold text-slate-500 bg-slate-100 dark:bg-slate-700 dark:text-slate-300 px-2.5 py-1 rounded-md mb-2 inline-block">
                                {mat.subject}
                            </span>
                            <h3 className="font-bold text-slate-800 dark:text-slate-100 text-lg mb-1 truncate" title={mat.file_name}>
                                {mat.file_name}
                            </h3>
                            <p className="text-xs font-medium text-slate-400 dark:text-slate-500 mb-5">
                                업로드: {format(new Date(mat.uploaded_at), 'yyyy.MM.dd HH:mm')}
                            </p>

                            <button
                                onClick={() => handleDownload(mat.id, mat.file_name)}
                                className="w-full flex items-center justify-center gap-2 py-2.5 bg-slate-50 hover:bg-slate-100 dark:bg-slate-900/50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 font-bold rounded-xl border border-slate-200 dark:border-slate-700 transition-colors pointer-events-auto"
                            >
                                <FileDown size={18} /> 다운로드
                            </button>
                        </div>
                    ))
                )}
            </div>

        </div>
    );
}
