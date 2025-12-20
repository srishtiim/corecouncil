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
    const [statusMessage, setStatusMessage] = useState("Convening Council...");
    const [councilState, setCouncilState] = useState(null);

    const [streamingContent, setStreamingContent] = useState({});

    const handleRunCouncil = async () => {
        if (!query.trim()) return;

        setLoading(true);
        setCouncilState({ round_1_opinions: {}, context_used: [], final_decision: null });
        setStreamingContent({});
        setStatusMessage("Initializing Council...");

        const eventSource = api.streamCouncil(query);

        eventSource.onmessage = (event) => {
            // Default handler if needed, but we use named events
        };

        eventSource.addEventListener("status", (e) => {
            setStatusMessage(e.data);
        });

        eventSource.addEventListener("token", (e) => {
            const data = JSON.parse(e.data);
            setStreamingContent(prev => ({
                ...prev,
                [data.role]: (prev[data.role] || "") + data.token
            }));
        });

        eventSource.addEventListener("agent_complete", (e) => {
            const { role, data } = JSON.parse(e.data);
            setCouncilState(prev => ({
                ...prev,
                round_1_opinions: {
                    ...prev.round_1_opinions,
                    [role]: data
                }
            }));
            // Clear streaming content for this role as it's now official
            setStreamingContent(prev => {
                const next = { ...prev };
                delete next[role];
                return next;
            });
        });

        eventSource.addEventListener("result", (e) => {
            const finalResult = JSON.parse(e.data);
            setCouncilState(finalResult);
            eventSource.close();
            setLoading(false);
            setStatusMessage("Session Completed");
        });

        eventSource.onerror = (err) => {
            console.error("EventSource failed:", err);
            eventSource.close();
            setLoading(false);
            // Only alert if we didn't finish gracefully
            if (statusMessage !== "Session Completed") {
                alert("Connection lost. Please try again.");
            }
        };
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
                        {/* Render Finalized Opinions */}
                        {Object.entries(councilState.round_1_opinions).map(([role, opinion]) => (
                            <AgentOpinion key={role} role={role} opinion={opinion} />
                        ))}

                        {/* Render Streaming Content */}
                        {Object.entries(streamingContent).map(([role, text]) => (
                            <div key={role} className={`p-5 rounded-xl border shadow-sm ${AGENT_COLORS[role] || "bg-gray-50"} animate-pulse`}>
                                <div className="flex items-center gap-2 mb-3">
                                    <h3 className="font-bold">{role}</h3>
                                    <span className="text-xs px-2 py-1 bg-white/50 rounded-full">Thinking...</span>
                                </div>
                                <div className="text-sm whitespace-pre-wrap font-mono opacity-80">{text}</div>
                            </div>
                        ))}
                    </div>

                    {/* CEO Decision */}
                    <CEODecision decision={councilState.final_decision} />

                    {/* Context Used */}
                    {Array.isArray(councilState.context_used) && (
                        <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
                            <h4 className="text-sm font-medium text-gray-500 mb-2 uppercase tracking-wider">Context Source</h4>
                            <div className="flex flex-wrap gap-2">
                                {councilState.context_used.map((ctx, i) => (
                                    <div key={i} className="text-xs text-gray-400 bg-white px-2 py-1 rounded border border-gray-100 max-w-md truncate">
                                        {typeof ctx === 'string' ? ctx : JSON.stringify(ctx)}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                </div>
            )}
        </div>
    );
}

// Sub-components for Safety

function AgentOpinion({ role, opinion }) {
    if (!opinion) return null;

    // Safety: Handle if opinion is just a string (fallback)
    if (typeof opinion === 'string') {
        return (
            <div className={`p-5 rounded-xl border shadow-sm ${AGENT_COLORS[role] || "bg-gray-50"}`}>
                <div className="flex items-center gap-2 mb-3">
                    <h3 className="font-bold">{role}</h3>
                </div>
                <div className="text-sm whitespace-pre-wrap">{opinion}</div>
            </div>
        );
    }

    const args = Array.isArray(opinion.arguments) ? opinion.arguments : (opinion.arguments ? [opinion.arguments] : []);
    const evidence = Array.isArray(opinion.evidence) ? opinion.evidence : (opinion.evidence ? [opinion.evidence] : []);

    return (
        <div className={`p-5 rounded-xl border shadow-sm ${AGENT_COLORS[role] || "bg-gray-50"}`}>
            <div className="flex items-center gap-2 mb-3">
                <div className="p-2 bg-white/20 rounded-full">
                    <User className="w-4 h-4" />
                </div>
                <h3 className="font-bold">{role}</h3>
            </div>
            <div className="space-y-3">
                <div className="flex justify-between items-start">
                    <div className="text-sm font-semibold opacity-90">{opinion.position || "No position stated"}</div>
                    {opinion.confidence && (
                        <span className="text-xs px-2 py-1 bg-white/50 rounded-full font-mono">
                            {(Number(opinion.confidence) * 100).toFixed(0)}% Conf
                        </span>
                    )}
                </div>

                {args.length > 0 && (
                    <ul className="text-sm space-y-1 list-disc list-inside opacity-80">
                        {args.map((arg, idx) => (
                            <li key={idx}>{typeof arg === 'string' ? arg : JSON.stringify(arg)}</li>
                        ))}
                    </ul>
                )}

                {evidence.length > 0 && (
                    <div className="text-xs italic border-l-2 border-current pl-2 opacity-70">
                        "{typeof evidence[0] === 'string' ? evidence[0] : JSON.stringify(evidence[0])}"
                    </div>
                )}
            </div>
        </div>
    );
}

function CEODecision({ decision }) {
    if (!decision) return null;

    const isObj = typeof decision === 'object';
    const finalDecisionText = isObj ? decision.final_decision : decision;

    // Safety checks for arrays
    const tradeoffs = isObj && Array.isArray(decision.tradeoffs) ? decision.tradeoffs : [];
    const conflicts = isObj && Array.isArray(decision.conflicts) ? decision.conflicts : [];

    return (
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

                <div className="space-y-6">
                    <div className="prose prose-invert max-w-none text-slate-300 leading-relaxed font-light text-lg whitespace-pre-wrap">
                        {typeof finalDecisionText === 'string' ? finalDecisionText : JSON.stringify(finalDecisionText)}
                    </div>

                    {isObj && (
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-6 border-t border-white/10 text-sm">
                            {tradeoffs.length > 0 && (
                                <div>
                                    <h4 className="font-semibold text-indigo-200 mb-2">Key Tradeoffs</h4>
                                    <ul className="list-disc list-inside space-y-1 text-slate-400">
                                        {tradeoffs.map((t, i) => <li key={i}>{typeof t === 'string' ? t : JSON.stringify(t)}</li>)}
                                    </ul>
                                </div>
                            )}
                            {conflicts.length > 0 && (
                                <div>
                                    <h4 className="font-semibold text-red-200 mb-2">Resolved Conflicts</h4>
                                    <ul className="list-disc list-inside space-y-1 text-slate-400">
                                        {conflicts.map((c, i) => <li key={i}>{typeof c === 'string' ? c : JSON.stringify(c)}</li>)}
                                    </ul>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
