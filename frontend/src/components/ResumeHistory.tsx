import { useState, useEffect } from 'react';
import { X, FileText, Trash2, Eye, Clock, AlertCircle } from 'lucide-react';
import { getResumes, deleteResume } from '../services/api';
import { Resume, OptimizeResponse } from '../types';
import toast from 'react-hot-toast';

interface ResumeHistoryProps {
  onSelect: (resume: OptimizeResponse) => void;
  onClose: () => void;
}

export default function ResumeHistory({ onSelect, onClose }: ResumeHistoryProps) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadResumes();
  }, []);

  const loadResumes = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getResumes();
      setResumes(data);
    } catch (err) {
      console.error('Failed to load resumes:', err);
      setError('Failed to load history. Make sure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this resume?')) return;

    try {
      await deleteResume(id);
      setResumes((prev) => prev.filter((r) => r._id !== id));
      toast.success('Resume deleted');
    } catch {
      toast.error('Failed to delete resume');
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return (
          <span className="px-2 py-1 text-xs rounded-full bg-green-500/20 text-green-400">
            Completed
          </span>
        );
      case 'processing':
        return (
          <span className="px-2 py-1 text-xs rounded-full bg-yellow-500/20 text-yellow-400">
            Processing
          </span>
        );
      case 'failed':
        return (
          <span className="px-2 py-1 text-xs rounded-full bg-red-500/20 text-red-400">
            Failed
          </span>
        );
      default:
        return (
          <span className="px-2 py-1 text-xs rounded-full bg-slate-500/20 text-slate-400">
            Pending
          </span>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold mb-1">Resume History</h2>
          <p className="text-slate-400">View and manage your optimized resumes</p>
        </div>
        <button
          onClick={onClose}
          className="p-2 rounded-lg hover:bg-slate-700 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Content */}
      {isLoading ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4">
            <div className="w-10 h-10 border-4 border-primary-500 border-t-transparent rounded-full animate-spin" />
            <p className="text-slate-400">Loading history...</p>
          </div>
        </div>
      ) : error ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4 text-center">
            <div className="p-4 rounded-full bg-red-500/20">
              <AlertCircle className="w-8 h-8 text-red-400" />
            </div>
            <p className="text-slate-400">{error}</p>
            <button
              onClick={loadResumes}
              className="px-4 py-2 rounded-lg glass-light hover:bg-slate-700/50 transition-all text-sm"
            >
              Try Again
            </button>
          </div>
        </div>
      ) : resumes.length === 0 ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4 text-center">
            <div className="p-4 rounded-full bg-slate-700/50">
              <FileText className="w-8 h-8 text-slate-400" />
            </div>
            <div>
              <p className="text-lg font-medium mb-1">No resumes yet</p>
              <p className="text-slate-400">
                Start by optimizing your first resume
              </p>
            </div>
            <button
              onClick={onClose}
              className="px-4 py-2 rounded-lg bg-gradient-to-r from-primary-600 to-accent-600 hover:from-primary-500 hover:to-accent-500 transition-all text-sm"
            >
              Get Started
            </button>
          </div>
        </div>
      ) : (
        <div className="grid gap-4">
          {resumes.map((resume) => (
            <div
              key={resume._id}
              className="glass rounded-xl p-4 hover:bg-slate-700/30 transition-all cursor-pointer group"
              onClick={() => resume.status === 'completed' && onSelect(resume as OptimizeResponse)}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-start gap-4 flex-1 min-w-0">
                  <div className="p-3 rounded-lg bg-primary-500/20 flex-shrink-0">
                    <FileText className="w-5 h-5 text-primary-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 mb-1">
                      <h3 className="font-medium truncate">
                        {resume.fileName || 'Untitled Resume'}
                      </h3>
                      {getStatusBadge(resume.status)}
                    </div>
                    <div className="flex items-center gap-4 text-sm text-slate-400">
                      <span className="flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {formatDate(resume.createdAt)}
                      </span>
                      {resume.analysis?.matchScore !== undefined && (
                        <span className="text-primary-400">
                          {resume.analysis.matchScore}% match
                        </span>
                      )}
                    </div>
                    {resume.jobDescription && (
                      <p className="mt-2 text-sm text-slate-500 truncate">
                        {resume.jobDescription.slice(0, 100)}...
                      </p>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  {resume.status === 'completed' && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelect(resume as OptimizeResponse);
                      }}
                      className="p-2 rounded-lg hover:bg-slate-600 transition-colors"
                      title="View"
                    >
                      <Eye className="w-4 h-4 text-slate-400" />
                    </button>
                  )}
                  <button
                    onClick={(e) => handleDelete(resume._id, e)}
                    className="p-2 rounded-lg hover:bg-red-500/20 transition-colors"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4 text-red-400" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
