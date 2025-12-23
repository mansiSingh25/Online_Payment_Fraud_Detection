import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type ResumeDocument = Resume & Document;

@Schema({ timestamps: true })
export class Resume {
  @Prop({ required: true })
  originalContent: string;

  @Prop()
  optimizedContent: string;

  @Prop()
  jobDescription: string;

  @Prop()
  fileName: string;

  @Prop({ default: 'pending' })
  status: string; // pending, processing, completed, failed

  @Prop({ type: Object })
  analysis: {
    matchScore: number;
    keywordsMatched: string[];
    keywordsMissing: string[];
    suggestions: string[];
  };

  @Prop()
  createdAt: Date;

  @Prop()
  updatedAt: Date;
}

export const ResumeSchema = SchemaFactory.createForClass(Resume);
