import {
  Controller,
  Post,
  Body,
  HttpCode,
  HttpStatus,
} from '@nestjs/common';
import { OptimizationService } from './optimization.service';
import { OptimizeResumeDto } from './dto/optimize-resume.dto';

@Controller('optimize')
export class OptimizationController {
  constructor(private readonly optimizationService: OptimizationService) {}

  @Post()
  @HttpCode(HttpStatus.OK)
  async optimizeResume(@Body() dto: OptimizeResumeDto) {
    return this.optimizationService.optimizeResume(dto);
  }
}
