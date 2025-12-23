import { ResumeService } from './resume.service';
import { CreateResumeDto } from './dto/create-resume.dto';
export declare class ResumeController {
    private readonly resumeService;
    constructor(resumeService: ResumeService);
    create(createResumeDto: CreateResumeDto): Promise<import("./schemas/resume.schema").Resume>;
    findAll(): Promise<import("./schemas/resume.schema").Resume[]>;
    findOne(id: string): Promise<import("./schemas/resume.schema").Resume>;
    delete(id: string): Promise<void>;
}
