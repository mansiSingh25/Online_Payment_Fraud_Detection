"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (this && this.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.OptimizationService = void 0;
const common_1 = require("@nestjs/common");
const resume_service_1 = require("../resume/resume.service");
const openai_1 = __importDefault(require("openai"));
let OptimizationService = class OptimizationService {
    constructor(resumeService) {
        this.resumeService = resumeService;
        this.openai = null;
        if (process.env.OPENAI_API_KEY) {
            this.openai = new openai_1.default({
                apiKey: process.env.OPENAI_API_KEY,
            });
        }
    }
    async optimizeResume(dto) {
        const resume = await this.resumeService.create({
            originalContent: dto.resumeContent,
            fileName: dto.fileName,
        });
        await this.resumeService.update(resume._id, {
            jobDescription: dto.jobDescription,
            status: 'processing',
        });
        try {
            const result = await this.performOptimization(dto.resumeContent, dto.jobDescription);
            const updatedResume = await this.resumeService.update(resume._id, {
                optimizedContent: result.optimizedResume,
                analysis: result.analysis,
                status: 'completed',
            });
            return updatedResume;
        }
        catch (error) {
            await this.resumeService.update(resume._id, {
                status: 'failed',
            });
            throw error;
        }
    }
    async performOptimization(resumeContent, jobDescription) {
        if (this.openai) {
            return this.optimizeWithOpenAI(resumeContent, jobDescription);
        }
        return this.optimizeWithRules(resumeContent, jobDescription);
    }
    async optimizeWithOpenAI(resumeContent, jobDescription) {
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
                    content: 'You are an expert resume optimizer. Always respond with valid JSON.',
                },
                { role: 'user', content: prompt },
            ],
            temperature: 0.7,
            response_format: { type: 'json_object' },
        });
        const content = response.choices[0].message.content;
        return JSON.parse(content);
    }
    optimizeWithRules(resumeContent, jobDescription) {
        const jdKeywords = this.extractKeywords(jobDescription);
        const resumeKeywords = this.extractKeywords(resumeContent);
        const keywordsMatched = jdKeywords.filter((kw) => resumeKeywords.some((rk) => rk.toLowerCase().includes(kw.toLowerCase()) ||
            kw.toLowerCase().includes(rk.toLowerCase())));
        const keywordsMissing = jdKeywords.filter((kw) => !resumeKeywords.some((rk) => rk.toLowerCase().includes(kw.toLowerCase()) ||
            kw.toLowerCase().includes(rk.toLowerCase())));
        const matchScore = Math.round((keywordsMatched.length / Math.max(jdKeywords.length, 1)) * 100);
        const suggestions = this.generateSuggestions(keywordsMissing, resumeContent, jobDescription);
        const optimizedResume = this.enhanceResume(resumeContent, keywordsMissing, jobDescription);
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
    extractKeywords(text) {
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
        const foundKeywords = [];
        const textLower = text.toLowerCase();
        for (const keyword of allKeywords) {
            if (textLower.includes(keyword.toLowerCase())) {
                foundKeywords.push(keyword);
            }
        }
        const capitalizedWords = text.match(/\b[A-Z][a-zA-Z]*(?:\.[a-zA-Z]+)?\b/g) || [];
        const filtered = capitalizedWords.filter((word) => word.length > 2 && !['The', 'And', 'For', 'With', 'From'].includes(word));
        return [...new Set([...foundKeywords, ...filtered])];
    }
    generateSuggestions(missingKeywords, resumeContent, jobDescription) {
        const suggestions = [];
        if (missingKeywords.length > 0) {
            suggestions.push(`Consider adding these relevant keywords: ${missingKeywords.slice(0, 5).join(', ')}`);
        }
        if (!resumeContent.toLowerCase().includes('achievement')) {
            suggestions.push('Add quantifiable achievements to demonstrate impact (e.g., "Increased sales by 20%")');
        }
        if (!resumeContent.match(/\d+%|\d+\+/)) {
            suggestions.push('Include metrics and numbers to quantify your accomplishments');
        }
        if (resumeContent.split('\n').length < 20) {
            suggestions.push('Consider expanding your experience descriptions with more details');
        }
        if (jobDescription.toLowerCase().includes('team') &&
            !resumeContent.toLowerCase().includes('team')) {
            suggestions.push('Highlight team collaboration experiences as the role involves teamwork');
        }
        if (jobDescription.toLowerCase().includes('lead') &&
            !resumeContent.toLowerCase().includes('lead')) {
            suggestions.push('Emphasize any leadership or mentoring experiences you have');
        }
        return suggestions;
    }
    enhanceResume(resumeContent, missingKeywords, jobDescription) {
        let enhanced = resumeContent;
        if (!enhanced.toLowerCase().includes('summary') &&
            !enhanced.toLowerCase().includes('objective')) {
            const summary = this.generateSummary(jobDescription, missingKeywords);
            enhanced = `PROFESSIONAL SUMMARY\n${summary}\n\n${enhanced}`;
        }
        if (!enhanced.toLowerCase().includes('skills')) {
            const relevantSkills = missingKeywords.filter((kw) => ['JavaScript', 'TypeScript', 'Python', 'React', 'Node.js', 'AWS',
                'Docker', 'Git', 'SQL', 'MongoDB', 'REST', 'API'].includes(kw));
            if (relevantSkills.length > 0) {
                enhanced += `\n\nKEY SKILLS\n${relevantSkills.join(' • ')}`;
            }
        }
        enhanced = this.improveActionVerbs(enhanced);
        return enhanced;
    }
    generateSummary(jobDescription, missingKeywords) {
        const roleMatch = jobDescription.match(/(software engineer|developer|manager|analyst|designer|consultant)/i);
        const role = roleMatch ? roleMatch[1] : 'professional';
        const keySkills = missingKeywords.slice(0, 3).join(', ');
        return `Results-driven ${role} with a proven track record of delivering high-quality solutions. ` +
            `Experienced in ${keySkills || 'modern technologies'} with strong problem-solving abilities ` +
            `and excellent communication skills. Committed to continuous learning and driving team success.`;
    }
    improveActionVerbs(content) {
        const weakVerbs = {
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
};
exports.OptimizationService = OptimizationService;
exports.OptimizationService = OptimizationService = __decorate([
    (0, common_1.Injectable)(),
    __metadata("design:paramtypes", [resume_service_1.ResumeService])
], OptimizationService);
//# sourceMappingURL=optimization.service.js.map