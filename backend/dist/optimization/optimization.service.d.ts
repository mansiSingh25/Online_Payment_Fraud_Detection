import { ResumeService } from '../resume/resume.service';
import { OptimizeResumeDto } from './dto/optimize-resume.dto';
export declare class OptimizationService {
    private readonly resumeService;
    private openai;
    constructor(resumeService: ResumeService);
    optimizeResume(dto: OptimizeResumeDto): Promise<any>;
    private performOptimization;
    private optimizeWithOpenAI;
    private optimizeWithRules;
    private extractKeywords;
    private generateSuggestions;
    private enhanceResume;
    private generateSummary;
    private improveActionVerbs;
}
