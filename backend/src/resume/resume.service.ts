import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Resume, ResumeDocument } from './schemas/resume.schema';
import { CreateResumeDto } from './dto/create-resume.dto';

@Injectable()
export class ResumeService {
  constructor(
    @InjectModel(Resume.name) private resumeModel: Model<ResumeDocument>,
  ) {}

  async create(createResumeDto: CreateResumeDto): Promise<Resume> {
    const createdResume = new this.resumeModel(createResumeDto);
    return createdResume.save();
  }

  async findAll(): Promise<Resume[]> {
    return this.resumeModel.find().sort({ createdAt: -1 }).exec();
  }

  async findOne(id: string): Promise<Resume> {
    const resume = await this.resumeModel.findById(id).exec();
    if (!resume) {
      throw new NotFoundException(`Resume with ID ${id} not found`);
    }
    return resume;
  }

  async update(id: string, updateData: Partial<Resume>): Promise<Resume> {
    const updatedResume = await this.resumeModel
      .findByIdAndUpdate(id, updateData, { new: true })
      .exec();
    if (!updatedResume) {
      throw new NotFoundException(`Resume with ID ${id} not found`);
    }
    return updatedResume;
  }

  async delete(id: string): Promise<void> {
    const result = await this.resumeModel.findByIdAndDelete(id).exec();
    if (!result) {
      throw new NotFoundException(`Resume with ID ${id} not found`);
    }
  }
}
