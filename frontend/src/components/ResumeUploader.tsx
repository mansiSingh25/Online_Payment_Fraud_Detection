import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X, ArrowRight, Edit3 } from 'lucide-react';
import toast from 'react-hot-toast';

interface ResumeUploaderProps {
  content: string;
  fileName: string;
  onContentChange: (content: string) => void;
  onFileNameChange: (name: string) => void;
  onNext: () => void;
}

export default function ResumeUploader({
  content,
  fileName,
  onContentChange,
  onFileNameChange,
  onNext,
}: ResumeUploaderProps) {
  const [isEditing, setIsEditing] = useState(!content);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (file) {
        onFileNameChange(file.name);

        // Handle text files directly
        if (file.type === 'text/plain' || file.name.endsWith('.txt')) {
          const reader = new FileReader();
          reader.onload = (e) => {
            const text = e.target?.result as string;
            onContentChange(text);
            setIsEditing(false);
            toast.success('Resume uploaded successfully!');
          };
          reader.readAsText(file);
        } else if (file.type === 'application/pdf') {
          // For PDF files, show a message about pasting content
          toast.error(
            'PDF parsing requires server processing. Please paste your resume content directly.',
            { duration: 5000 }
          );
        } else {
          // For other file types, try to read as text
          const reader = new FileReader();
          reader.onload = (e) => {
            const text = e.target?.result as string;
            onContentChange(text);
            setIsEditing(false);
            toast.success('Resume content loaded!');
          };
          reader.onerror = () => {
            toast.error('Could not read file. Please paste your resume content.');
          };
          reader.readAsText(file);
        }
      }
    },
    [onContentChange, onFileNameChange]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/plain': ['.txt'],
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxFiles: 1,
  });

  const handleClear = () => {
    onContentChange('');
    onFileNameChange('');
    setIsEditing(true);
  };

  const handleNext = () => {
    if (!content.trim()) {
      toast.error('Please add your resume content first');
      return;
    }
    onNext();
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold mb-2">Upload Your Resume</h2>
        <p className="text-slate-400">
          Drag and drop your resume file or paste the content directly
        </p>
      </div>

      {/* File Upload Zone */}
      <div
        {...getRootProps()}
        className={`relative p-8 rounded-2xl border-2 border-dashed transition-all cursor-pointer ${
          isDragActive
            ? 'border-primary-500 bg-primary-500/10'
            : 'border-slate-600 hover:border-primary-500/50 hover:bg-slate-800/50'
        }`}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center gap-4">
          <div className={`p-4 rounded-full ${
            isDragActive ? 'bg-primary-500/20' : 'bg-slate-700/50'
          }`}>
            <Upload className={`w-8 h-8 ${
              isDragActive ? 'text-primary-400' : 'text-slate-400'
            }`} />
          </div>
          <div className="text-center">
            <p className="text-lg font-medium mb-1">
              {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume'}
            </p>
            <p className="text-sm text-slate-500">
              Supports TXT files • Or click to browse
            </p>
          </div>
        </div>
      </div>

      {/* Divider */}
      <div className="flex items-center gap-4">
        <div className="flex-1 h-px bg-slate-700" />
        <span className="text-slate-500 text-sm">or paste directly</span>
        <div className="flex-1 h-px bg-slate-700" />
      </div>

      {/* Text Area */}
      <div className="relative">
        {content && !isEditing ? (
          <div className="glass rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-green-500/20">
                  <FileText className="w-5 h-5 text-green-400" />
                </div>
                <div>
                  <p className="font-medium">{fileName || 'Resume'}</p>
                  <p className="text-sm text-slate-400">
                    {content.split(/\s+/).length} words
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setIsEditing(true)}
                  className="p-2 rounded-lg hover:bg-slate-700 transition-colors"
                  title="Edit"
                >
                  <Edit3 className="w-4 h-4 text-slate-400" />
                </button>
                <button
                  onClick={handleClear}
                  className="p-2 rounded-lg hover:bg-slate-700 transition-colors"
                  title="Clear"
                >
                  <X className="w-4 h-4 text-slate-400" />
                </button>
              </div>
            </div>
            <div className="max-h-64 overflow-y-auto scrollbar-thin">
              <pre className="whitespace-pre-wrap text-sm text-slate-300 font-sans">
                {content.length > 1000 ? content.slice(0, 1000) + '...' : content}
              </pre>
            </div>
          </div>
        ) : (
          <textarea
            value={content}
            onChange={(e) => onContentChange(e.target.value)}
            placeholder="Paste your resume content here...

Example:
JOHN DOE
Software Engineer

EXPERIENCE
Senior Developer at Tech Company (2020 - Present)
• Led development of microservices architecture
• Improved application performance by 40%
• Mentored junior developers

SKILLS
JavaScript, TypeScript, React, Node.js, AWS..."
            className="w-full h-80 px-4 py-3 rounded-2xl glass-light text-slate-200 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-primary-500/50 resize-none scrollbar-thin"
          />
        )}
      </div>

      {/* Next Button */}
      <div className="flex justify-end">
        <button
          onClick={handleNext}
          disabled={!content.trim()}
          className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-primary-600 to-accent-600 hover:from-primary-500 hover:to-accent-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium"
        >
          Continue
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
