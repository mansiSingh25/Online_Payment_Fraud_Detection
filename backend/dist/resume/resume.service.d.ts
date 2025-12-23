import { Model } from 'mongoose';
import { Resume, ResumeDocument } from './schemas/resume.schema';
import { CreateResumeDto } from './dto/create-resume.dto';
export declare class ResumeService {
    private resumeModel;
    constructor(resumeModel: Model<ResumeDocument>);
    create(createResumeDto: CreateResumeDto): Promise<Resume>;
    findAll(): Promise<Resume[]>;
    findOne(id: string): Promise<Resume>;
    update(id: string, updateData: Partial<Resume>): Promise<Resume>;
    delete(id: string): Promise<void>;
}
