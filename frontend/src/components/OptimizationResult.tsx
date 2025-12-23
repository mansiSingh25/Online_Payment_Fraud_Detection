import { useState } from 'react';
import {
  Check,
  X,
  Lightbulb,
  Copy,
  Download,
  RefreshCw,
  TrendingUp,
  Target,
  AlertCircle,
} from 'lucide-react';
import { OptimizeResponse } from '../types';
import toast from 'react-hot-toast';

interface OptimizationResultProps {
  result: OptimizeResponse;
  onReset: () => void;
}

export default function OptimizationResult({
  result,
  onReset,
}: OptimizationResultProps) {
  const [activeTab, setActiveTab] = useState<'optimized' | 'original' | 'comparison'>('optimized');
  const { analysis, optimizedContent, originalContent } = result;

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-400';
    if (score >= 60) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getScoreGradient = (score: number) => {
    if (score >= 80) return 'from-green-500 to-emerald-500';
    if (score >= 60) return 'from-yellow-500 to-orange-500';
    return 'from-red-500 to-rose-500';
  };

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(optimizedContent || '');
      toast.success('Resume copied to clipboard!');
    } catch {
      toast.error('Failed to copy to clipboard');
    }
  };

  const downloadResume = () => {
    const blob = new Blob([optimizedContent || ''], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'optimized-resume.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast.success('Resume downloaded!');
  };

  return (
    <div className="space-y-6">
      {/* Header with Score */}
      <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 mb-8">
        <div>
          <h2 className="text-2xl font-bold mb-2">Optimization Complete!</h2>
          <p className="text-slate-400">
            Your resume has been tailored to match the job description
          </p>
        </div>
        <button
          onClick={onReset}
          className="flex items-center gap-2 px-4 py-2 rounded-xl glass-light hover:bg-slate-700/50 transition-all"
        >
          <RefreshCw className="w-4 h-4" />
          Start Over
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Match Score */}
        <div className="glass rounded-2xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className={`p-2 rounded-lg bg-gradient-to-br ${getScoreGradient(analysis?.matchScore || 0)}`}>
              <Target className="w-5 h-5 text-white" />
            </div>
            <span className="font-medium">Match Score</span>
          </div>
          <div className="flex items-end gap-2">
            <span className={`text-4xl font-bold ${getScoreColor(analysis?.matchScore || 0)}`}>
              {analysis?.matchScore || 0}%
            </span>
            <span className="text-slate-500 mb-1">compatibility</span>
          </div>
          <div className="mt-4 h-2 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={`h-full bg-gradient-to-r ${getScoreGradient(analysis?.matchScore || 0)} transition-all duration-1000`}
              style={{ width: `${analysis?.matchScore || 0}%` }}
            />
          </div>
        </div>

        {/* Keywords Matched */}
        <div className="glass rounded-2xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-lg bg-green-500/20">
              <Check className="w-5 h-5 text-green-400" />
            </div>
            <span className="font-medium">Keywords Matched</span>
          </div>
          <div className="flex items-end gap-2">
            <span className="text-4xl font-bold text-green-400">
              {analysis?.keywordsMatched?.length || 0}
            </span>
            <span className="text-slate-500 mb-1">found</span>
          </div>
          <div className="mt-4 flex flex-wrap gap-2 max-h-20 overflow-y-auto scrollbar-thin">
            {analysis?.keywordsMatched?.slice(0, 5).map((keyword, i) => (
              <span
                key={i}
                className="px-2 py-1 text-xs rounded-lg bg-green-500/20 text-green-400"
              >
                {keyword}
              </span>
            ))}
            {(analysis?.keywordsMatched?.length || 0) > 5 && (
              <span className="px-2 py-1 text-xs rounded-lg bg-slate-700 text-slate-400">
                +{(analysis?.keywordsMatched?.length || 0) - 5} more
              </span>
            )}
          </div>
        </div>

        {/* Keywords Missing */}
        <div className="glass rounded-2xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-lg bg-orange-500/20">
              <AlertCircle className="w-5 h-5 text-orange-400" />
            </div>
            <span className="font-medium">Keywords to Add</span>
          </div>
          <div className="flex items-end gap-2">
            <span className="text-4xl font-bold text-orange-400">
              {analysis?.keywordsMissing?.length || 0}
            </span>
            <span className="text-slate-500 mb-1">missing</span>
          </div>
          <div className="mt-4 flex flex-wrap gap-2 max-h-20 overflow-y-auto scrollbar-thin">
            {analysis?.keywordsMissing?.slice(0, 5).map((keyword, i) => (
              <span
                key={i}
                className="px-2 py-1 text-xs rounded-lg bg-orange-500/20 text-orange-400"
              >
                {keyword}
              </span>
            ))}
            {(analysis?.keywordsMissing?.length || 0) > 5 && (
              <span className="px-2 py-1 text-xs rounded-lg bg-slate-700 text-slate-400">
                +{(analysis?.keywordsMissing?.length || 0) - 5} more
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Suggestions */}
      {analysis?.suggestions && analysis.suggestions.length > 0 && (
        <div className="glass rounded-2xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-lg bg-primary-500/20">
              <Lightbulb className="w-5 h-5 text-primary-400" />
            </div>
            <span className="font-medium">Improvement Suggestions</span>
          </div>
          <ul className="space-y-3">
            {analysis.suggestions.map((suggestion, i) => (
              <li key={i} className="flex items-start gap-3 text-slate-300">
                <TrendingUp className="w-4 h-4 text-primary-400 mt-1 flex-shrink-0" />
                <span>{suggestion}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Resume Content Tabs */}
      <div className="glass rounded-2xl overflow-hidden">
        {/* Tab Headers */}
        <div className="flex border-b border-slate-700">
          {[
            { id: 'optimized', label: 'Optimized Resume' },
            { id: 'original', label: 'Original' },
            { id: 'comparison', label: 'Side by Side' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as typeof activeTab)}
              className={`flex-1 px-4 py-3 text-sm font-medium transition-all ${
                activeTab === tab.id
                  ? 'bg-slate-700/50 text-white border-b-2 border-primary-500'
                  : 'text-slate-400 hover:text-white hover:bg-slate-700/30'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        <div className="p-6">
          {/* Action Buttons */}
          <div className="flex items-center justify-end gap-2 mb-4">
            <button
              onClick={copyToClipboard}
              className="flex items-center gap-2 px-4 py-2 rounded-lg glass-light hover:bg-slate-700/50 transition-all text-sm"
            >
              <Copy className="w-4 h-4" />
              Copy
            </button>
            <button
              onClick={downloadResume}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-gradient-to-r from-primary-600 to-accent-600 hover:from-primary-500 hover:to-accent-500 transition-all text-sm"
            >
              <Download className="w-4 h-4" />
              Download
            </button>
          </div>

          {/* Content */}
          {activeTab === 'optimized' && (
            <div className="prose-resume max-h-[600px] overflow-y-auto scrollbar-thin">
              <pre className="whitespace-pre-wrap font-sans text-sm">
                {optimizedContent}
              </pre>
            </div>
          )}

          {activeTab === 'original' && (
            <div className="prose-resume max-h-[600px] overflow-y-auto scrollbar-thin">
              <pre className="whitespace-pre-wrap font-sans text-sm text-slate-400">
                {originalContent}
              </pre>
            </div>
          )}

          {activeTab === 'comparison' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 max-h-[600px] overflow-y-auto scrollbar-thin">
              <div>
                <h4 className="text-sm font-medium text-slate-400 mb-2 flex items-center gap-2">
                  <X className="w-4 h-4 text-red-400" />
                  Original
                </h4>
                <div className="p-4 rounded-xl bg-slate-800/50 h-[500px] overflow-y-auto scrollbar-thin">
                  <pre className="whitespace-pre-wrap font-sans text-sm text-slate-400">
                    {originalContent}
                  </pre>
                </div>
              </div>
              <div>
                <h4 className="text-sm font-medium text-slate-400 mb-2 flex items-center gap-2">
                  <Check className="w-4 h-4 text-green-400" />
                  Optimized
                </h4>
                <div className="p-4 rounded-xl bg-slate-800/50 h-[500px] overflow-y-auto scrollbar-thin">
                  <pre className="whitespace-pre-wrap font-sans text-sm text-slate-200">
                    {optimizedContent}
                  </pre>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
