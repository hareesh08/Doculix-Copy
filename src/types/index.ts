export type UserRole = 'admin' | 'user';

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  credits: number;
  isActive: boolean;
  createdAt: string;
}

export type JobStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';

export interface Job {
  id: string;
  name: string;
  status: JobStatus;
  filesCount: number;
  pagesCount: number;
  creditsUsed: number;
  progress: number;
  eta?: string;
  createdAt: string;
  completedAt?: string;
  keywords: string[];
}

export interface CreditTransaction {
  id: string;
  type: 'purchase' | 'usage' | 'refund' | 'adjustment';
  amount: number;
  description: string;
  createdAt: string;
}

export interface SystemMetrics {
  cpu: number;
  memory: number;
  disk: number;
  activeJobs: number;
  queueLength: number;
}
