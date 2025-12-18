import React, { useState } from 'react';
import { MessageSquare, Play, RefreshCw, User, Briefcase, ChevronRight } from 'lucide-react';
import { api } from '../services/api';

const AGENT_COLORS = {
    "Marketing Head": "bg-purple-100 text-purple-800 border-purple-200",
    "Finance Head": "bg-green-100 text-green-800 border-green-200",
    "Product Head": "bg-blue-100 text-blue-800 border-blue-200",
    "Legal Head": "bg-red-100 text-red-800 border-red-200",
    "CEO": "bg-slate-800 text-white border-slate-700",
};

export function CouncilDashboard() {
    const [query, setQuery] = useState("");
    const [loading, setLoading] = useState(false);
    const [councilState, setCouncilState] = useState(null);

    const pollStatus = async (sessionId) => {
        const interval = setInterval(async () => {
            try {
                const res = await api.getCouncilStatus(sessionId);
                const status = res.data.status;

                if (status === 'completed') {
                    clearInterval(interval);
                    setCouncilState(res.data.result);
                    setLoading(false);
                } else if (status === 'error') {
                    clearInterval(interval);
                    setLoading(false);
                    alert(`Council Session Failed: ${res.data.error}`);
                }
                // If 'queued' or 'running', continue polling
            } catch (err) {
                console.error("Polling Error", err);
                clearInterval(interval);
                setLoading(false);
                alert("Failed to check session status.");
            }
        }, 3000); // Check every 3 seconds
    };

    const handleRunCouncil = async () => {
        if (!query.trim()) return;

        setLoading(true);
        setCouncilState(null);
        try {
            const response = await api.runCouncil(query);
            const sessionId = response.data.session_id;
            pollStatus(sessionId);
        } catch (err) {
            console.error(err);
            setLoading(false);
            alert("Failed to start council session.");
        }
    };

    return (
        <div className="space-y-6">
            {/* Query Section */}
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                    <MessageSquare className="w-5 h-5 text-indigo-600" />
                    Council Query
                </h2>
                <div className="flex gap-3">
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="E.g., Should we invest $5M in the new AI initiative?"
                        className="flex-1 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                        onKeyDown={(e) => e.key === 'Enter' && handleRunCouncil()}
                    />
                    <button
                        onClick={handleRunCouncil}
                        disabled={loading || !query.trim()}
                        className="bg-indigo-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
                    >
                        {loading ? (
                            <>
                                <RefreshCw className="w-5 h-5 animate-spin" />
                                <span>{statusMessage}</span>
                            </>
                        ) : (
                            <>
                                <Play className="w-5 h-5" />
                                <span>Convene Council</span>
                            </>
                        )}
                    </button>
                </div>
            </div>

            {/* Results Section */}
            {councilState && (
                <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">

                    {/* Round 1: Opinions */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {Object.entries(councilState.round_1_opinions).map(([role, opinion]) => (
                            <div key={role} className={`p-5 rounded-xl border shadow-sm ${AGENT_COLORS[role] || "bg-gray-50"}`}>
                                <div className="flex items-center gap-2 mb-3">
                                    <div className="p-2 bg-white/20 rounded-full">
                                        <User className="w-4 h-4" />
                                    </div>
                                    <h3 className="font-bold">{role}</h3>
                                </div>
                                <div className="text-sm whitespace-pre-wrap leading-relaxed opacity-90">
                                    {opinion}
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* CEO Decision */}
                    <div className="bg-slate-900 text-white p-8 rounded-2xl shadow-xl border border-slate-700 relative overflow-hidden">
                        <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl -mr-32 -mt-32"></div>

                        <div className="relative z-10">
                            <div className="flex items-center gap-3 mb-6">
                                <div className="p-3 bg-indigo-500 rounded-lg">
                                    <Briefcase className="w-6 h-6 text-white" />
                                </div>
                                <div>
                                    <h3 className="text-2xl font-bold bg-gradient-to-r from-indigo-200 to-white bg-clip-text text-transparent">
                                        Final Decision
                                    </h3>
                                    <p className="text-slate-400 text-sm">Synthesized by CEO Agent</p>
                                </div>
                            </div>

                            <div className="prose prose-invert max-w-none text-slate-300 leading-relaxed font-light text-lg whitespace-pre-wrap">
                                {councilState.final_decision}
                            </div>
                        </div>
                    </div>

                    {/* Context Used */}
                    <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
                        <h4 className="text-sm font-medium text-gray-500 mb-2 uppercase tracking-wider">Context Source</h4>
                        <div className="flex flex-wrap gap-2">
                            {councilState.context_used.map((ctx, i) => (
                                <div key={i} className="text-xs text-gray-400 bg-white px-2 py-1 rounded border border-gray-100 max-w-md truncate">
                                    {ctx}
                                </div>
                            ))}
                        </div>
                    </div>

                </div>
            )}
        </div>
    );
}
