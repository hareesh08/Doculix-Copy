import { create } from 'zustand';
import type { User, Job, CreditTransaction } from '@/types';
import { authApi, userApi, jobsApi } from '@/lib/api';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => Promise<void>;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  
  login: async (email: string, password: string) => {
    try {
      set({ isLoading: true });
      const response = await authApi.login(email, password);
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('refresh_token', response.refresh_token);
      set({ user: response.user, isAuthenticated: true, isLoading: false });
      return true;
    } catch (error) {
      set({ isLoading: false });
      console.error('Login failed:', error);
      return false;
    }
  },
  
  logout: async () => {
    try {
      await authApi.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      set({ user: null, isAuthenticated: false });
    }
  },
  
  loadUser: async () => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      set({ isAuthenticated: false, user: null });
      return;
    }
    
    try {
      set({ isLoading: true });
      const user = await authApi.getCurrentUser();
      set({ user, isAuthenticated: true, isLoading: false });
    } catch (error) {
      console.error('Failed to load user:', error);
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      set({ user: null, isAuthenticated: false, isLoading: false });
    }
  },
}));

interface JobsState {
  jobs: Job[];
  isLoading: boolean;
  fetchJobs: () => Promise<void>;
  getJob: (id: string) => Job | undefined;
  refreshJob: (id: string) => Promise<void>;
}

export const useJobsStore = create<JobsState>((set, get) => ({
  jobs: [],
  isLoading: false,
  
  fetchJobs: async () => {
    try {
      set({ isLoading: true });
      const jobs = await jobsApi.getJobs();
      set({ jobs, isLoading: false });
    } catch (error) {
      console.error('Failed to fetch jobs:', error);
      set({ isLoading: false });
    }
  },
  
  getJob: (id: string) => get().jobs.find(j => j.id === id),
  
  refreshJob: async (id: string) => {
    try {
      const job = await jobsApi.getJob(id);
      set(state => ({
        jobs: state.jobs.map(j => j.id === id ? job : j)
      }));
    } catch (error) {
      console.error('Failed to refresh job:', error);
    }
  },
}));

interface CreditsState {
  balance: number;
  transactions: CreditTransaction[];
  isLoading: boolean;
  fetchCredits: () => Promise<void>;
  fetchTransactions: () => Promise<void>;
}

export const useCreditsStore = create<CreditsState>((set) => ({
  balance: 0,
  transactions: [],
  isLoading: false,
  
  fetchCredits: async () => {
    try {
      set({ isLoading: true });
      const { balance } = await userApi.getCredits();
      set({ balance, isLoading: false });
    } catch (error) {
      console.error('Failed to fetch credits:', error);
      set({ isLoading: false });
    }
  },
  
  fetchTransactions: async () => {
    try {
      set({ isLoading: true });
      const transactions = await userApi.getCreditTransactions();
      set({ transactions, isLoading: false });
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
      set({ isLoading: false });
    }
  },
}));
