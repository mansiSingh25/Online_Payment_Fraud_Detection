export interface Resume {
  _id: string;
  originalContent: string;
  optimizedContent?: string;
  jobDescription?: string;
  fileName?: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  analysis?: ResumeAnalysis;
  createdAt: string;
  updatedAt: string;
}

export interface ResumeAnalysis {
  matchScore: number;
  keywordsMatched: string[];
  keywordsMissing: string[];
  suggestions: string[];
}

export interface OptimizeRequest {
  resumeContent: string;
  jobDescription: string;
  fileName?: string;
}

export interface OptimizeResponse extends Resume {
  optimizedContent: string;
  analysis: ResumeAnalysis;
}
