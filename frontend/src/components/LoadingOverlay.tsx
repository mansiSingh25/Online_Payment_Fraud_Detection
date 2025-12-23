import { Sparkles } from 'lucide-react';

export default function LoadingOverlay() {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/80 backdrop-blur-sm">
      <div className="flex flex-col items-center gap-6 p-8">
        {/* Animated Icon */}
        <div className="relative">
          <div className="absolute inset-0 rounded-full bg-gradient-to-r from-primary-500 to-accent-500 blur-xl opacity-50 animate-pulse" />
          <div className="relative p-6 rounded-full bg-gradient-to-br from-primary-600 to-accent-600 animate-float">
            <Sparkles className="w-10 h-10 text-white" />
          </div>
        </div>

        {/* Text */}
        <div className="text-center">
          <h3 className="text-xl font-semibold mb-2">Optimizing Your Resume</h3>
          <p className="text-slate-400 max-w-xs">
            AI is analyzing your resume and tailoring it to match the job description...
          </p>
        </div>

        {/* Progress Steps */}
        <div className="flex flex-col gap-3 w-64">
          <LoadingStep text="Analyzing resume content" delay={0} />
          <LoadingStep text="Extracting job requirements" delay={1} />
          <LoadingStep text="Matching keywords" delay={2} />
          <LoadingStep text="Generating optimizations" delay={3} />
        </div>
      </div>
    </div>
  );
}

function LoadingStep({ text, delay }: { text: string; delay: number }) {
  return (
    <div
      className="flex items-center gap-3 text-sm"
      style={{ animation: `fadeIn 0.5s ease-out ${delay * 0.5}s both` }}
    >
      <div className="w-2 h-2 rounded-full bg-gradient-to-r from-primary-500 to-accent-500 animate-pulse" />
      <span className="text-slate-300">{text}</span>
    </div>
  );
}
