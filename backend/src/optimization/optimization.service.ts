import { Injectable } from '@nestjs/common';
import { ResumeService } from '../resume/resume.service';
import { OptimizeResumeDto } from './dto/optimize-resume.dto';
import OpenAI from 'openai';

interface OptimizationResult {
  optimizedResume: string;
  analysis: {
    matchScore: number;
    keywordsMatched: string[];
    keywordsMissing: string[];
    suggestions: string[];
  };
}

@Injectable()
export class OptimizationService {
  private openai: OpenAI | null = null;

  constructor(private readonly resumeService: ResumeService) {
    // Initialize OpenAI client if API key is available
    if (process.env.OPENAI_API_KEY) {
      this.openai = new OpenAI({
        apiKey: process.env.OPENAI_API_KEY,
      });
    }
  }

  async optimizeResume(dto: OptimizeResumeDto): Promise<any> {
    // Create resume record
    const resume = await this.resumeService.create({
      originalContent: dto.resumeContent,
      fileName: dto.fileName,
    });

    // Update with job description
    await this.resumeService.update((resume as any)._id, {
      jobDescription: dto.jobDescription,
      status: 'processing',
    });

    try {
      // Perform optimization
      const result = await this.performOptimization(
        dto.resumeContent,
        dto.jobDescription,
      );

      // Update resume with optimized content
      const updatedResume = await this.resumeService.update((resume as any)._id, {
        optimizedContent: result.optimizedResume,
        analysis: result.analysis,
        status: 'completed',
      });

      return updatedResume;
    } catch (error) {
      await this.resumeService.update((resume as any)._id, {
        status: 'failed',
      });
      throw error;
    }
  }

  private async performOptimization(
    resumeContent: string,
    jobDescription: string,
  ): Promise<OptimizationResult> {
    // If OpenAI is available, use it for optimization
    if (this.openai) {
      return this.optimizeWithOpenAI(resumeContent, jobDescription);
    }

    // Fallback to rule-based optimization
    return this.optimizeWithRules(resumeContent, jobDescription);
  }

  private async optimizeWithOpenAI(
    resumeContent: string,
    jobDescription: string,
  ): Promise<OptimizationResult> {
    const prompt = `You are an expert resume optimizer. Analyze the following resume against the job description and provide:
1. An optimized version of the resume tailored to the job description
2. A match score (0-100)
3. Keywords from the job description that are present in the resume
4. Important keywords that are missing
5. Specific suggestions for improvement

Resume:
${resumeContent}

Job Description:
${jobDescription}

Please respond in the following JSON format:
{
  "optimizedResume": "The full optimized resume text...",
  "analysis": {
    "matchScore": 75,
    "keywordsMatched": ["keyword1", "keyword2"],
    "keywordsMissing": ["keyword3", "keyword4"],
    "suggestions": ["suggestion1", "suggestion2"]
  }
}`;

    const response = await this.openai.chat.completions.create({
      model: 'gpt-4o',
      messages: [
        {
          role: 'system',
          content:
            'You are an expert resume optimizer. Always respond with valid JSON.',
        },
        { role: 'user', content: prompt },
      ],
      temperature: 0.7,
      response_format: { type: 'json_object' },
    });

    const content = response.choices[0].message.content;
    return JSON.parse(content);
  }

  private optimizeWithRules(
    resumeContent: string,
    jobDescription: string,
  ): OptimizationResult {
    // Extract keywords from job description
    const jdKeywords = this.extractKeywords(jobDescription);
    const resumeKeywords = this.extractKeywords(resumeContent);

    // Find matched and missing keywords
    const keywordsMatched = jdKeywords.filter((kw) =>
      resumeKeywords.some(
        (rk) => rk.toLowerCase().includes(kw.toLowerCase()) || 
               kw.toLowerCase().includes(rk.toLowerCase())
      ),
    );
    const keywordsMissing = jdKeywords.filter(
      (kw) =>
        !resumeKeywords.some(
          (rk) => rk.toLowerCase().includes(kw.toLowerCase()) ||
                 kw.toLowerCase().includes(rk.toLowerCase())
        ),
    );

    // Calculate match score
    const matchScore = Math.round(
      (keywordsMatched.length / Math.max(jdKeywords.length, 1)) * 100,
    );

    // Generate suggestions
    const suggestions = this.generateSuggestions(
      keywordsMissing,
      resumeContent,
      jobDescription,
    );

    // Optimize resume content
    const optimizedResume = this.enhanceResume(
      resumeContent,
      keywordsMissing,
      jobDescription,
    );

    return {
      optimizedResume,
      analysis: {
        matchScore,
        keywordsMatched,
        keywordsMissing,
        suggestions,
      },
    };
  }

  private extractKeywords(text: string): string[] {
    // Common tech and business keywords to look for
    const techKeywords = [
      'JavaScript', 'TypeScript', 'Python', 'Java', 'React', 'Angular', 'Vue',
      'Node.js', 'Express', 'NestJS', 'MongoDB', 'PostgreSQL', 'MySQL', 'Redis',
      'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'CI/CD', 'Git', 'Agile',
      'Scrum', 'REST', 'GraphQL', 'API', 'Microservices', 'Machine Learning',
      'Data Analysis', 'Cloud', 'DevOps', 'Testing', 'TDD', 'Leadership',
      'Communication', 'Problem Solving', 'Teamwork', 'Project Management',
      'SQL', 'NoSQL', 'Linux', 'HTML', 'CSS', 'SASS', 'Webpack', 'Vite',
      'Next.js', 'Tailwind', 'Bootstrap', 'Redux', 'MobX', 'Jest', 'Cypress',
    ];

    const softSkills = [
      'leadership', 'communication', 'teamwork', 'problem-solving',
      'analytical', 'creative', 'detail-oriented', 'self-motivated',
      'collaborative', 'adaptable', 'innovative', 'strategic',
    ];

    const allKeywords = [...techKeywords, ...softSkills];
    const foundKeywords: string[] = [];
    const textLower = text.toLowerCase();

    for (const keyword of allKeywords) {
      if (textLower.includes(keyword.toLowerCase())) {
        foundKeywords.push(keyword);
      }
    }

    // Also extract capitalized words that might be technologies or skills
    const capitalizedWords = text.match(/\b[A-Z][a-zA-Z]*(?:\.[a-zA-Z]+)?\b/g) || [];
    const filtered = capitalizedWords.filter(
      (word) => word.length > 2 && !['The', 'And', 'For', 'With', 'From'].includes(word),
    );

    return [...new Set([...foundKeywords, ...filtered])];
  }

  private generateSuggestions(
    missingKeywords: string[],
    resumeContent: string,
    jobDescription: string,
  ): string[] {
    const suggestions: string[] = [];

    if (missingKeywords.length > 0) {
      suggestions.push(
        `Consider adding these relevant keywords: ${missingKeywords.slice(0, 5).join(', ')}`,
      );
    }

    if (!resumeContent.toLowerCase().includes('achievement')) {
      suggestions.push(
        'Add quantifiable achievements to demonstrate impact (e.g., "Increased sales by 20%")',
      );
    }

    if (!resumeContent.match(/\d+%|\d+\+/)) {
      suggestions.push(
        'Include metrics and numbers to quantify your accomplishments',
      );
    }

    if (resumeContent.split('\n').length < 20) {
      suggestions.push(
        'Consider expanding your experience descriptions with more details',
      );
    }

    if (jobDescription.toLowerCase().includes('team') && 
        !resumeContent.toLowerCase().includes('team')) {
      suggestions.push(
        'Highlight team collaboration experiences as the role involves teamwork',
      );
    }

    if (jobDescription.toLowerCase().includes('lead') && 
        !resumeContent.toLowerCase().includes('lead')) {
      suggestions.push(
        'Emphasize any leadership or mentoring experiences you have',
      );
    }

    return suggestions;
  }

  private enhanceResume(
    resumeContent: string,
    missingKeywords: string[],
    jobDescription: string,
  ): string {
    let enhanced = resumeContent;

    // Add a tailored summary section if not present
    if (!enhanced.toLowerCase().includes('summary') && 
        !enhanced.toLowerCase().includes('objective')) {
      const summary = this.generateSummary(jobDescription, missingKeywords);
      enhanced = `PROFESSIONAL SUMMARY\n${summary}\n\n${enhanced}`;
    }

    // Add skills section with missing keywords if they're relevant
    if (!enhanced.toLowerCase().includes('skills')) {
      const relevantSkills = missingKeywords.filter((kw) =>
        ['JavaScript', 'TypeScript', 'Python', 'React', 'Node.js', 'AWS', 
         'Docker', 'Git', 'SQL', 'MongoDB', 'REST', 'API'].includes(kw),
      );
      if (relevantSkills.length > 0) {
        enhanced += `\n\nKEY SKILLS\n${relevantSkills.join(' • ')}`;
      }
    }

    // Add action verb improvements
    enhanced = this.improveActionVerbs(enhanced);

    return enhanced;
  }

  private generateSummary(
    jobDescription: string,
    missingKeywords: string[],
  ): string {
    const roleMatch = jobDescription.match(
      /(software engineer|developer|manager|analyst|designer|consultant)/i,
    );
    const role = roleMatch ? roleMatch[1] : 'professional';

    const keySkills = missingKeywords.slice(0, 3).join(', ');

    return `Results-driven ${role} with a proven track record of delivering high-quality solutions. ` +
      `Experienced in ${keySkills || 'modern technologies'} with strong problem-solving abilities ` +
      `and excellent communication skills. Committed to continuous learning and driving team success.`;
  }

  private improveActionVerbs(content: string): string {
    const weakVerbs: { [key: string]: string } = {
      'worked on': 'Developed',
      'helped with': 'Contributed to',
      'was responsible for': 'Managed',
      'did': 'Executed',
      'made': 'Created',
      'got': 'Achieved',
    };

    let improved = content;
    for (const [weak, strong] of Object.entries(weakVerbs)) {
      const regex = new RegExp(weak, 'gi');
      improved = improved.replace(regex, strong);
    }

    return improved;
  }
}
