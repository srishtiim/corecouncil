import axios from 'axios';

const API_URL = 'http://localhost:8000/api/v1';

export const api = {
    health: () => axios.get(`${API_URL}/health`),

    ingest: async (files) => {
        const formData = new FormData();
        Array.from(files).forEach(file => {
            formData.append('files', file);
        });
        return axios.post(`${API_URL}/ingest`, formData);
    },

    query: async (q) => {
        return axios.get(`${API_URL}/query`, { params: { q } });
    },

    runCouncil: async (query, documentIds = []) => {
        return axios.post(`${API_URL}/council/run`, { query, document_ids: documentIds });
    },

    getCouncilStatus: async (sessionId) => {
        return axios.get(`${API_URL}/council/status/${sessionId}`);
    },

    testAgent: async (role, query) => {
        return axios.post(`${API_URL}/agent/test`, null, { params: { role, query } });
    },

    streamCouncil: (query) => {
        return new EventSource(`${API_URL}/council/stream?query=${encodeURIComponent(query)}`);
    }
};
