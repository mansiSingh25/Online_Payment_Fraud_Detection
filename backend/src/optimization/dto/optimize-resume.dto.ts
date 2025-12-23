import { IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class OptimizeResumeDto {
  @IsNotEmpty()
  @IsString()
  resumeContent: string;

  @IsNotEmpty()
  @IsString()
  jobDescription: string;

  @IsOptional()
  @IsString()
  fileName?: string;
}
