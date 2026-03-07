import React, { useState, useEffect } from 'react';
import { FileText, Plus, RefreshCw, Trash2, ArrowRight } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import mermaid from 'mermaid';
import client from '../api/client';
import useAuthStore from '../store/authStore';

export default function ClassRecordsView() {
    const { user } = useAuthStore();
    const [records, setRecords] = useState([]);
    const [loading, setLoading] = useState(false);
    const [selectedRecordId, setSelectedRecordId] = useState(null);

    // 모달
    const [isAddModalOpen, setIsAddModalOpen] = useState(false);
    const [newTitle, setNewTitle] = useState('');
    const [newFullText, setNewFullText] = useState('');

    // 탭 상태 (요약/강조/시각화/전문)
    const [activeTab, setActiveTab] = useState('summary');

    useEffect(() => {
        fetchRecords();
        mermaid.initialize({ startOnLoad: true, theme: 'default' });
    }, []);

    const fetchRecords = async () => {
        try {
            setLoading(true);
            const res = await client.get('/cb/records/');
            setRecords(res.data);
        } catch (err) {
            console.error(err);
            alert('목록을 불러오는데 실패했습니다.');
        } finally {
            setLoading(false);
        }
    };

    const handleAddSubmit = async (e) => {
        e.preventDefault();
        if (!newTitle.trim() || !newFullText.trim()) {
            alert('제목과 수업 전문을 입력해주세요.');
            return;
        }

        try {
            await client.post('/cb/records/', {
                title: newTitle,
                full_text: newFullText
            });
            alert('분석 의뢰가 성공적으로 등록되었습니다.');
            setIsAddModalOpen(false);
            setNewTitle('');
            setNewFullText('');
            fetchRecords(); // 목록 갱신
        } catch (err) {
            console.error(err);
            alert(err.response?.data?.detail || '등록 실패');
        }
    };

    const handleDelete = async (e, id) => {
        e.stopPropagation();
        if (!window.confirm('기록을 삭제하시겠습니까?')) return;
        try {
            await client.delete(`/cb/records/${id}`);
            if (selectedRecordId === id) setSelectedRecordId(null);
            fetchRecords();
        } catch (err) {
            console.error(err);
            alert('삭제 실패');
        }
    };

    const selectedRecord = records.find(r => r.id === selectedRecordId);

    // Mermaid 렌더링 헬퍼
    useEffect(() => {
        if (activeTab === 'mermaid' && selectedRecord?.mermaid_graph) {
            mermaid.contentLoaded();
        }
    }, [activeTab, selectedRecord]);

    return (
        <div className="flex flex-col md:flex-row h-[calc(100vh-4rem)] md:h-[calc(100vh-4rem)] bg-gray-50/50">

            {/* 1) 좌측 목록 패널 */}
            <div className={`${selectedRecordId ? 'hidden md:flex' : 'flex'} w-full md:w-80 flex-col border-r bg-white h-full`}>
                <div className="p-4 border-b flex justify-between items-center">
                    <h2 className="text-lg font-bold flex items-center gap-2">
                        <FileText className="w-5 h-5 text-blue-600" />
                        수업 기록
                    </h2>
                    <div className="flex gap-2">
                        <button onClick={fetchRecords} className="p-1.5 text-gray-500 hover:bg-gray-100 rounded">
                            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                        </button>
                        {user?.role === 'admin' && (
                            <button onClick={() => setIsAddModalOpen(true)} className="p-1.5 text-white bg-blue-600 hover:bg-blue-700 rounded shadow">
                                <Plus className="w-4 h-4" />
                            </button>
                        )}
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto p-2 space-y-2">
                    {records.length === 0 && !loading && (
                        <div className="text-center py-8 text-gray-500 text-sm">기록이 없습니다.</div>
                    )}
                    {records.map(r => (
                        <div
                            key={r.id}
                            onClick={() => setSelectedRecordId(r.id)}
                            className={`p-3 rounded-lg border cursor-pointer transition-colors ${selectedRecordId === r.id ? 'bg-blue-50 border-blue-200' : 'hover:bg-gray-50'}`}
                        >
                            <div className="flex justify-between items-start">
                                <h3 className="font-medium text-gray-900 line-clamp-1">{r.title}</h3>
                                {user?.role === 'admin' && (
                                    <button onClick={(e) => handleDelete(e, r.id)} className="text-gray-400 hover:text-red-500">
                                        <Trash2 className="w-4 h-4" />
                                    </button>
                                )}
                            </div>
                            <div className="text-xs text-gray-500 mt-1 flex justify-between items-center">
                                <span>{new Date(r.created_at).toLocaleDateString()}</span>
                                <span className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${r.status === '완료' ? 'bg-green-100 text-green-700' :
                                        r.status === '분석중' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
                                    }`}>
                                    {r.status}
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* 2) 우측 상세 패널 */}
            <div className={`flex-1 flex flex-col h-full overflow-hidden bg-white ${!selectedRecordId ? 'hidden md:flex items-center justify-center' : ''}`}>
                {!selectedRecordId ? (
                    <div className="text-center text-gray-400">
                        <FileText className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                        <p>목록에서 수업 기록을 선택해주세요</p>
                    </div>
                ) : (
                    <>
                        <div className="border-b p-4 pb-0 bg-white shadow-sm z-10">
                            <div className="flex items-center gap-2 mb-4">
                                <button className="md:hidden" onClick={() => setSelectedRecordId(null)}>
                                    <ArrowRight className="w-5 h-5 text-gray-500 rotate-180" />
                                </button>
                                <h2 className="text-xl font-bold">{selectedRecord.title}</h2>
                            </div>

                            <div className="flex space-x-4 border-b">
                                {[
                                    { id: 'summary', name: '📝 요약' },
                                    { id: 'highlights', name: '💡 강조사항' },
                                    { id: 'mermaid', name: '📊 마인드맵' },
                                    { id: 'full', name: '📄 수업 전문' },
                                ].map(tab => (
                                    <button
                                        key={tab.id}
                                        onClick={() => setActiveTab(tab.id)}
                                        className={`pb-2 px-1 text-sm font-medium transition-colors border-b-2 ${activeTab === tab.id ? 'border-blue-600 text-blue-600' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                                            }`}
                                    >
                                        {tab.name}
                                    </button>
                                ))}
                            </div>
                        </div>

                        <div className="flex-1 overflow-y-auto p-4 lg:p-8 bg-gray-50/30">
                            {selectedRecord.status === '분석중' ? (
                                <div className="flex flex-col items-center justify-center h-full text-blue-600 space-y-4">
                                    <RefreshCw className="w-8 h-8 animate-spin" />
                                    <p className="font-medium animate-pulse">LLM이 수업 내용을 분석중입니다...</p>
                                </div>
                            ) : selectedRecord.status === '에러발생' ? (
                                <div className="text-red-500 text-center py-8">
                                    분석 중 문제가 발생했습니다. 원본 텍스트를 확인해주세요.
                                </div>
                            ) : (
                                <div className="bg-white p-6 rounded-xl shadow-sm border max-w-4xl mx-auto prose prose-blue">
                                    {activeTab === 'summary' && (
                                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{selectedRecord.summary || '내용이 없습니다.'}</ReactMarkdown>
                                    )}
                                    {activeTab === 'highlights' && (
                                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{selectedRecord.highlights || '내용이 없습니다.'}</ReactMarkdown>
                                    )}
                                    {activeTab === 'mermaid' && (
                                        <div className="mermaid flex justify-center py-4 bg-gray-50 rounded-lg border">
                                            {selectedRecord.mermaid_graph || '그래프 데이터가 없습니다.'}
                                        </div>
                                    )}
                                    {activeTab === 'full' && (
                                        <div className="whitespace-pre-wrap text-sm text-gray-700 leading-relaxed font-mono">
                                            {selectedRecord.full_text}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    </>
                )}
            </div>

            {/* 등록 모달 */}
            {isAddModalOpen && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
                    <div className="bg-white rounded-xl shadow-xl w-full max-w-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-4 border-b flex justify-between items-center bg-gray-50">
                            <h3 className="text-lg font-bold">새 수업 기록 등록</h3>
                            <button onClick={() => setIsAddModalOpen(false)} className="text-gray-400 hover:text-gray-600">✕</button>
                        </div>

                        <form onSubmit={handleAddSubmit} className="flex-1 overflow-y-auto p-4 space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">수업 제목</label>
                                <input
                                    type="text"
                                    required
                                    value={newTitle}
                                    onChange={e => setNewTitle(e.target.value)}
                                    className="w-full border rounded-lg p-2.5 focus:ring-2 focus:ring-blue-500 outline-none"
                                    placeholder="예: 3월 2주차 국어 문학 기초강의"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1 flex justify-between">
                                    <span>수업 전문 (클로바노트 등 음성 텍스트)</span>
                                    <span className="text-xs text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full">LLM 분석 대상</span>
                                </label>
                                <textarea
                                    required
                                    value={newFullText}
                                    onChange={e => setNewFullText(e.target.value)}
                                    className="w-full border rounded-lg p-3 h-64 font-mono text-sm focus:ring-2 focus:ring-blue-500 outline-none resize-none"
                                    placeholder="클로바노트 변환 결과나 수업 스크립트 원문을 붙여넣으세요..."
                                />
                            </div>
                        </form>

                        <div className="p-4 border-t bg-gray-50 flex justify-end gap-2">
                            <button
                                type="button"
                                onClick={() => setIsAddModalOpen(false)}
                                className="px-4 py-2 text-gray-600 bg-white border rounded-lg hover:bg-gray-50 font-medium"
                            >
                                취소
                            </button>
                            <button
                                onClick={handleAddSubmit}
                                className="px-4 py-2 text-white bg-blue-600 rounded-lg hover:bg-blue-700 font-medium flex items-center gap-2"
                            >
                                <FileText className="w-4 h-4" />
                                분석 요청
                            </button>
                        </div>
                    </div>
                </div>
            )}

        </div>
    );
}
