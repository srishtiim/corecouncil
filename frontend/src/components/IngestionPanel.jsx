import React, { useState } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import { api } from '../services/api';

export function IngestionPanel() {
    const [uploading, setUploading] = useState(false);
    const [results, setResults] = useState([]);
    const [error, setError] = useState(null);

    const handleFileChange = async (e) => {
        if (!e.target.files.length) return;

        setUploading(true);
        setError(null);
        setResults([]);

        try {
            const response = await api.ingest(e.target.files);
            setResults(response.data.results);
        } catch (err) {
            const errorMessage = err.response?.data?.detail || err.message || "Failed to upload files.";
            setError(`Upload failed: ${errorMessage}`);
            console.error("Upload Error Details:", err);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <Upload className="w-5 h-5 text-blue-600" />
                Document Ingestion
            </h2>

            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:bg-gray-50 transition-colors">
                <input
                    type="file"
                    multiple
                    onChange={handleFileChange}
                    className="hidden"
                    id="file-upload"
                    accept=".pdf,.docx,.txt,.md"
                />
                <label htmlFor="file-upload" className="cursor-pointer block">
                    <FileText className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                    <p className="text-gray-600 font-medium">Click to upload documents</p>
                    <p className="text-sm text-gray-500 mt-1">PDF, DOCX, TXT, MD</p>
                </label>
            </div>

            {uploading && (
                <div className="mt-4 text-blue-600 text-sm font-medium animate-pulse">
                    Processing documents...
                </div>
            )}

            {error && (
                <div className="mt-4 p-3 bg-red-50 text-red-700 rounded-lg flex items-center gap-2 text-sm">
                    <AlertCircle className="w-4 h-4" />
                    {error}
                </div>
            )}

            {results.length > 0 && (
                <div className="mt-4 space-y-2">
                    {results.map((res, idx) => (
                        <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg text-sm">
                            <span className="font-medium text-gray-700 truncate max-w-[200px]">{res.filename}</span>
                            {res.status === 'success' ? (
                                <span className="text-green-600 flex items-center gap-1">
                                    <CheckCircle className="w-4 h-4" />
                                    Processed ({res.chunks} chunks)
                                </span>
                            ) : (
                                <span className="text-red-500 flex items-center gap-1">
                                    <AlertCircle className="w-4 h-4" />
                                    Failed: {res.error}
                                </span>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
