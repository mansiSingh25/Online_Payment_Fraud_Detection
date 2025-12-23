import { Document } from 'mongoose';
export type ResumeDocument = Resume & Document;
export declare class Resume {
    originalContent: string;
    optimizedContent: string;
    jobDescription: string;
    fileName: string;
    status: string;
    analysis: {
        matchScore: number;
        keywordsMatched: string[];
        keywordsMissing: string[];
        suggestions: string[];
    };
    createdAt: Date;
    updatedAt: Date;
}
export declare const ResumeSchema: import("mongoose").Schema<Resume, import("mongoose").Model<Resume, any, any, any, Document<unknown, any, Resume, any, {}> & Resume & {
    _id: import("mongoose").Types.ObjectId;
} & {
    __v: number;
}, any>, {}, {}, {}, {}, import("mongoose").DefaultSchemaOptions, Resume, Document<unknown, {}, import("mongoose").FlatRecord<Resume>, {}, import("mongoose").ResolveSchemaOptions<import("mongoose").DefaultSchemaOptions>> & import("mongoose").FlatRecord<Resume> & {
    _id: import("mongoose").Types.ObjectId;
} & {
    __v: number;
}>;
