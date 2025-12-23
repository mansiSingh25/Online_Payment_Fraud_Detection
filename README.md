# Resume Optimizer AI

An AI-powered resume optimization application that tailors your resume to match job descriptions, helping you increase your chances of landing interviews.

![Resume Optimizer AI](https://img.shields.io/badge/AI-Resume%20Optimizer-blue?style=for-the-badge&logo=openai)

## Features

- **AI-Powered Optimization**: Uses advanced AI (OpenAI GPT-4) to analyze and optimize your resume
- **Keyword Analysis**: Identifies matched and missing keywords from job descriptions
- **Match Score**: Get a compatibility score showing how well your resume matches the job
- **Smart Suggestions**: Receive actionable suggestions to improve your resume
- **Resume History**: Save and view previously optimized resumes
- **Side-by-Side Comparison**: Compare original and optimized versions
- **Export Options**: Copy to clipboard or download as text file

## Tech Stack

### Backend
- **NestJS** - Progressive Node.js framework
- **MongoDB** - NoSQL database for storing resumes
- **Mongoose** - MongoDB object modeling
- **OpenAI API** - AI-powered resume optimization (optional)

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Fast build tool
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Beautiful icons
- **React Hot Toast** - Notifications

## Prerequisites

- Node.js 18+ 
- MongoDB (local or cloud instance like MongoDB Atlas)
- npm or yarn
- OpenAI API key (optional - enables AI optimization)

## Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd resume-optimizer
```

### 2. Setup Backend

```bash
cd backend

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Edit .env with your configuration
# - Set MONGODB_URI to your MongoDB connection string
# - Set OPENAI_API_KEY for AI-powered optimization (optional)

# Start the development server
npm run start:dev
```

The backend will run on `http://localhost:3001`

### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will run on `http://localhost:5173`

### 4. Setup MongoDB

**Option A: Local MongoDB**
```bash
# Install MongoDB Community Edition
# https://www.mongodb.com/docs/manual/installation/

# Start MongoDB service
mongod
```

**Option B: MongoDB Atlas (Cloud)**
1. Create a free account at [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create a cluster
3. Get your connection string
4. Update `MONGODB_URI` in backend `.env` file

## Environment Variables

### Backend (.env)

```env
# Server Configuration
PORT=3001

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/resume-optimizer

# OpenAI Configuration (Optional)
OPENAI_API_KEY=your_openai_api_key_here
```

### Frontend (.env)

```env
# API Configuration
VITE_API_URL=http://localhost:3001
```

## API Endpoints

### Resume Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/resumes` | Create a new resume |
| GET | `/resumes` | Get all resumes |
| GET | `/resumes/:id` | Get a specific resume |
| DELETE | `/resumes/:id` | Delete a resume |

### Optimization Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/optimize` | Optimize a resume against a job description |

### Request Body for Optimization

```json
{
  "resumeContent": "Your resume content here...",
  "jobDescription": "The job description to match...",
  "fileName": "optional-filename.txt"
}
```

### Response

```json
{
  "_id": "...",
  "originalContent": "...",
  "optimizedContent": "...",
  "jobDescription": "...",
  "status": "completed",
  "analysis": {
    "matchScore": 75,
    "keywordsMatched": ["JavaScript", "React", "..."],
    "keywordsMissing": ["Kubernetes", "..."],
    "suggestions": ["Add more quantifiable achievements", "..."]
  }
}
```

## How It Works

1. **Upload Resume**: Paste your resume content or upload a text file
2. **Enter Job Description**: Paste the job description you're targeting
3. **AI Analysis**: The system analyzes both documents and:
   - Extracts keywords from the job description
   - Matches them against your resume
   - Calculates a compatibility score
   - Identifies missing important keywords
   - Generates optimization suggestions
4. **Get Results**: Receive your optimized resume with:
   - Enhanced content tailored to the job
   - Match score percentage
   - List of matched/missing keywords
   - Actionable improvement suggestions

## Development

### Running Tests

```bash
# Backend tests
cd backend
npm run test

# Backend e2e tests
npm run test:e2e
```

### Building for Production

```bash
# Backend
cd backend
npm run build

# Frontend
cd frontend
npm run build
```

### Linting

```bash
# Backend
cd backend
npm run lint

# Frontend
cd frontend
npm run lint
```

## Project Structure

```
resume-optimizer/
├── backend/
│   ├── src/
│   │   ├── main.ts                 # Application entry point
│   │   ├── app.module.ts           # Root module
│   │   ├── resume/                 # Resume module
│   │   │   ├── resume.module.ts
│   │   │   ├── resume.controller.ts
│   │   │   ├── resume.service.ts
│   │   │   ├── schemas/
│   │   │   │   └── resume.schema.ts
│   │   │   └── dto/
│   │   │       └── create-resume.dto.ts
│   │   └── optimization/           # Optimization module
│   │       ├── optimization.module.ts
│   │       ├── optimization.controller.ts
│   │       ├── optimization.service.ts
│   │       └── dto/
│   │           └── optimize-resume.dto.ts
│   ├── package.json
│   └── tsconfig.json
├── frontend/
│   ├── src/
│   │   ├── main.tsx               # Application entry point
│   │   ├── App.tsx                # Main app component
│   │   ├── index.css              # Global styles
│   │   ├── components/            # React components
│   │   │   ├── ResumeUploader.tsx
│   │   │   ├── JobDescriptionInput.tsx
│   │   │   ├── OptimizationResult.tsx
│   │   │   ├── ResumeHistory.tsx
│   │   │   └── LoadingOverlay.tsx
│   │   ├── services/              # API services
│   │   │   └── api.ts
│   │   └── types/                 # TypeScript types
│   │       └── index.ts
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
└── README.md
```

## Screenshots

### Upload Resume
Upload your existing resume or paste the content directly.

### Job Description Input
Enter the job description you want to optimize your resume for.

### Optimization Results
View your match score, matched/missing keywords, and download your optimized resume.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you have any questions or need help, please open an issue on GitHub.

---

Made with ❤️ using NestJS, React, and AI
