import { IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class CreateResumeDto {
  @IsNotEmpty()
  @IsString()
  originalContent: string;

  @IsOptional()
  @IsString()
  fileName?: string;
}
