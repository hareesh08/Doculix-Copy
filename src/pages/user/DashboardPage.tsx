import { Link } from 'react-router-dom';
import { useAuthStore } from '@/store';
import { useJobsStore, useCreditsStore } from '@/store';
import { StatCard } from '@/components/common/StatCard';
import { StatusBadge } from '@/components/common/StatusBadge';
import { FileText, CreditCard, FolderOpen, Plus, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';

const DashboardPage = () => {
  const user = useAuthStore((s) => s.user);
  const jobs = useJobsStore((s) => s.jobs);
  const balance = useCreditsStore((s) => s.balance);
  const recentJobs = jobs.slice(0, 4);

  const activeJobs = jobs.filter((j) => j.status === 'processing').length;
  const completedJobs = jobs.filter((j) => j.status === 'completed').length;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            Welcome back, <span className="gradient-text">{user?.name?.split(' ')[0]}</span>
          </h1>
          <p className="text-sm text-muted-foreground mt-1">Here's what's happening with your OCR jobs</p>
        </div>
        <Link to="/dashboard/jobs/new">
          <Button className="gap-2">
            <Plus size={16} />
            New Job
          </Button>
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Credit Balance"
          value={balance.toLocaleString()}
          icon={<CreditCard size={16} />}
          variant="primary"
        />
        <StatCard label="Active Jobs" value={activeJobs} icon={<FileText size={16} />} />
        <StatCard label="Completed" value={completedJobs} icon={<FileText size={16} />} change="+12%" />
        <StatCard label="Storage Used" value="2.4 GB" icon={<FolderOpen size={16} />} />
      </div>

      {/* Recent Jobs */}
      <div className="rounded-lg border border-border bg-card">
        <div className="flex items-center justify-between p-4 border-b border-border">
          <h2 className="text-sm font-semibold">Recent Jobs</h2>
          <Link to="/dashboard/jobs" className="text-xs text-primary hover:underline flex items-center gap-1">
            View all <ArrowRight size={12} />
          </Link>
        </div>
        <div className="divide-y divide-border">
          {recentJobs.map((job) => (
            <Link
              key={job.id}
              to={`/dashboard/jobs/${job.id}`}
              className="flex items-center justify-between p-4 hover:bg-muted/50 transition-colors"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-sm font-medium truncate">{job.name}</span>
                  <StatusBadge status={job.status} />
                </div>
                <div className="flex items-center gap-3 text-xs text-muted-foreground">
                  <span>{job.filesCount} files</span>
                  <span>{job.pagesCount} pages</span>
                  <span>{job.createdAt}</span>
                </div>
              </div>
              {job.status === 'processing' && (
                <div className="w-32 ml-4">
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="text-muted-foreground">{job.progress}%</span>
                    {job.eta && <span className="text-primary font-mono">{job.eta}</span>}
                  </div>
                  <Progress value={job.progress} className="h-1.5" />
                </div>
              )}
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
