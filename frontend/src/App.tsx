import { useState } from 'react';
import { Sparkles, FileText, Briefcase, History } from 'lucide-react';
import ResumeUploader from './components/ResumeUploader';
import JobDescriptionInput from './components/JobDescriptionInput';
import OptimizationResult from './components/OptimizationResult';
import ResumeHistory from './components/ResumeHistory';
import LoadingOverlay from './components/LoadingOverlay';
import { optimizeResume } from './services/api';
import { OptimizeResponse } from './types';
import toast from 'react-hot-toast';

function App() {
  const [resumeContent, setResumeContent] = useState('');
  const [fileName, setFileName] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [result, setResult] = useState<OptimizeResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [activeStep, setActiveStep] = useState(1);

  const handleOptimize = async () => {
    if (!resumeContent.trim()) {
      toast.error('Please upload or paste your resume first');
      return;
    }
    if (!jobDescription.trim()) {
      toast.error('Please enter the job description');
      return;
    }

    setIsLoading(true);
    try {
      const response = await optimizeResume({
        resumeContent,
        jobDescription,
        fileName,
      });
      setResult(response);
      setActiveStep(3);
      toast.success('Resume optimized successfully!');
    } catch (error) {
      console.error('Optimization failed:', error);
      toast.error('Failed to optimize resume. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setResumeContent('');
    setFileName('');
    setJobDescription('');
    setResult(null);
    setActiveStep(1);
  };

  const handleSelectFromHistory = (resume: OptimizeResponse) => {
    setResult(resume);
    setResumeContent(resume.originalContent);
    setJobDescription(resume.jobDescription || '');
    setFileName(resume.fileName || '');
    setActiveStep(3);
    setShowHistory(false);
  };

  return (
    <div className="min-h-screen text-slate-100">
      {isLoading && <LoadingOverlay />}
      
      {/* Header */}
      <header className="border-b border-slate-700/50 glass sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500">
                <Sparkles className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gradient">Resume Optimizer AI</h1>
                <p className="text-xs text-slate-400">Tailor your resume for any job</p>
              </div>
            </div>
            <button
              onClick={() => setShowHistory(!showHistory)}
              className="flex items-center gap-2 px-4 py-2 rounded-lg glass-light hover:bg-slate-700/50 transition-all"
            >
              <History className="w-4 h-4" />
              <span className="hidden sm:inline">History</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {showHistory ? (
          <ResumeHistory 
            onSelect={handleSelectFromHistory} 
            onClose={() => setShowHistory(false)} 
          />
        ) : (
          <>
            {/* Progress Steps */}
            <div className="mb-8">
              <div className="flex items-center justify-center gap-4">
                {[
                  { step: 1, icon: FileText, label: 'Upload Resume' },
                  { step: 2, icon: Briefcase, label: 'Job Description' },
                  { step: 3, icon: Sparkles, label: 'Results' },
                ].map(({ step, icon: Icon, label }) => (
                  <div key={step} className="flex items-center">
                    <button
                      onClick={() => step < 3 && setActiveStep(step)}
                      className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${
                        activeStep >= step
                          ? 'bg-gradient-to-r from-primary-600 to-accent-600 text-white'
                          : 'glass-light text-slate-400'
                      }`}
                    >
                      <Icon className="w-4 h-4" />
                      <span className="hidden sm:inline">{label}</span>
                      <span className="sm:hidden">{step}</span>
                    </button>
                    {step < 3 && (
                      <div className={`w-8 sm:w-16 h-0.5 mx-2 ${
                        activeStep > step ? 'bg-gradient-to-r from-primary-500 to-accent-500' : 'bg-slate-700'
                      }`} />
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Content based on active step */}
            {activeStep === 1 && (
              <div className="max-w-3xl mx-auto">
                <ResumeUploader
                  content={resumeContent}
                  fileName={fileName}
                  onContentChange={setResumeContent}
                  onFileNameChange={setFileName}
                  onNext={() => setActiveStep(2)}
                />
              </div>
            )}

            {activeStep === 2 && (
              <div className="max-w-3xl mx-auto">
                <JobDescriptionInput
                  value={jobDescription}
                  onChange={setJobDescription}
                  onBack={() => setActiveStep(1)}
                  onOptimize={handleOptimize}
                  isLoading={isLoading}
                />
              </div>
            )}

            {activeStep === 3 && result && (
              <OptimizationResult
                result={result}
                onReset={handleReset}
              />
            )}
          </>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-700/50 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-slate-500 text-sm">
            Powered by AI • Built with NestJS & React
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
