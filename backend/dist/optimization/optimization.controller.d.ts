import { OptimizationService } from './optimization.service';
import { OptimizeResumeDto } from './dto/optimize-resume.dto';
export declare class OptimizationController {
    private readonly optimizationService;
    constructor(optimizationService: OptimizationService);
    optimizeResume(dto: OptimizeResumeDto): Promise<any>;
}
