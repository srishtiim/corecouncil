import React from 'react';
import { IngestionPanel } from './components/IngestionPanel';
import { CouncilDashboard } from './components/CouncilDashboard';
import { LayoutGrid } from 'lucide-react';

function App() {
  return (
    <div className="min-h-screen bg-gray-50 font-sans text-gray-900">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <LayoutGrid className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-xl font-bold text-gray-900 tracking-tight">
              Corporate AI Council
            </h1>
          </div>
          <div className="text-sm text-gray-500 font-medium">
            v1.0.0 (Beta)
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">

        <section>
          <div className="mb-4">
            <h2 className="text-lg font-semibold text-gray-900">1. Knowledge Base</h2>
            <p className="text-gray-500 text-sm">Upload documents to provide context for the council.</p>
          </div>
          <IngestionPanel />
        </section>

        <section>
          <div className="mb-4">
            <h2 className="text-lg font-semibold text-gray-900">2. Council Session</h2>
            <p className="text-gray-500 text-sm">Pose a question and watch the multi-agent system debate.</p>
          </div>
          <CouncilDashboard />
        </section>

      </main>
    </div>
  );
}

export default App;
