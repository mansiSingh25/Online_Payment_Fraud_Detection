import { ArrowLeft, Sparkles, Briefcase } from 'lucide-react';

interface JobDescriptionInputProps {
  value: string;
  onChange: (value: string) => void;
  onBack: () => void;
  onOptimize: () => void;
  isLoading: boolean;
}

export default function JobDescriptionInput({
  value,
  onChange,
  onBack,
  onOptimize,
  isLoading,
}: JobDescriptionInputProps) {
  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold mb-2">Enter Job Description</h2>
        <p className="text-slate-400">
          Paste the job description you're applying for
        </p>
      </div>

      {/* Job Description Header */}
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 rounded-lg bg-accent-500/20">
          <Briefcase className="w-5 h-5 text-accent-400" />
        </div>
        <div>
          <p className="font-medium">Target Position</p>
          <p className="text-sm text-slate-400">
            We'll optimize your resume to match this role
          </p>
        </div>
      </div>

      {/* Text Area */}
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Paste the job description here...

Example:
We are looking for a Senior Software Engineer to join our team.

Requirements:
• 5+ years of experience with JavaScript/TypeScript
• Strong experience with React and Node.js
• Experience with cloud services (AWS/GCP)
• Excellent problem-solving skills
• Strong communication abilities

Responsibilities:
• Design and implement scalable applications
• Lead technical discussions and code reviews
• Mentor junior team members..."
        className="w-full h-96 px-4 py-3 rounded-2xl glass-light text-slate-200 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-accent-500/50 resize-none scrollbar-thin"
      />

      {/* Word Count */}
      <div className="flex items-center justify-between text-sm text-slate-500">
        <span>{value.split(/\s+/).filter(Boolean).length} words</span>
        <span>Tip: Include the full job posting for best results</span>
      </div>

      {/* Action Buttons */}
      <div className="flex items-center justify-between">
        <button
          onClick={onBack}
          className="flex items-center gap-2 px-4 py-2 rounded-xl glass-light hover:bg-slate-700/50 transition-all"
        >
          <ArrowLeft className="w-4 h-4" />
          Back
        </button>

        <button
          onClick={onOptimize}
          disabled={!value.trim() || isLoading}
          className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-primary-600 to-accent-600 hover:from-primary-500 hover:to-accent-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium shadow-lg shadow-primary-500/20"
        >
          <Sparkles className="w-5 h-5" />
          Optimize Resume
        </button>
      </div>

      {/* Tips Section */}
      <div className="mt-8 p-6 rounded-2xl glass-light">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <span className="text-lg">💡</span> Tips for Better Results
        </h3>
        <ul className="space-y-2 text-sm text-slate-400">
          <li className="flex items-start gap-2">
            <span className="text-primary-400 mt-1">•</span>
            Include the complete job description, not just the title
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-400 mt-1">•</span>
            Keep both required and preferred qualifications
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-400 mt-1">•</span>
            Include company values if mentioned - they help tailor the tone
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-400 mt-1">•</span>
            More details = better optimization results
          </li>
        </ul>
      </div>
    </div>
  );
}
