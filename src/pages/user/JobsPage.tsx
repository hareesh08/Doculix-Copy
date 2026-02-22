import { Link } from 'react-router-dom';
import { useJobsStore } from '@/store';
import { StatusBadge } from '@/components/common/StatusBadge';
import { Plus, Search, Download, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Progress } from '@/components/ui/progress';
import { useState } from 'react';
import type { JobStatus } from '@/types';

const statusFilters: (JobStatus | 'all')[] = ['all', 'processing', 'completed', 'pending', 'failed'];

const JobsPage = () => {
  const jobs = useJobsStore((s) => s.jobs);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState<JobStatus | 'all'>('all');

  const filtered = jobs.filter((j) => {
    if (filter !== 'all' && j.status !== filter) return false;
    if (search && !j.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="max-w-6xl mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Jobs</h1>
        <Link to="/dashboard/jobs/new">
          <Button className="gap-2"><Plus size={16} /> New Job</Button>
        </Link>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 max-w-xs">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search jobs…"
            className="pl-8 h-9"
          />
          {search && (
            <button onClick={() => setSearch('')} className="absolute right-2.5 top-1/2 -translate-y-1/2 text-muted-foreground">
              <X size={14} />
            </button>
          )}
        </div>
        <div className="flex gap-1">
          {statusFilters.map((s) => (
            <button
              key={s}
              onClick={() => setFilter(s)}
              className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                filter === s
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-muted text-muted-foreground hover:text-foreground'
              }`}
            >
              {s === 'all' ? 'All' : s.charAt(0).toUpperCase() + s.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="rounded-lg border border-border bg-card overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-muted/50">
              <th className="text-left p-3 font-medium text-muted-foreground">Job Name</th>
              <th className="text-left p-3 font-medium text-muted-foreground">Status</th>
              <th className="text-left p-3 font-medium text-muted-foreground hidden md:table-cell">Files</th>
              <th className="text-left p-3 font-medium text-muted-foreground hidden md:table-cell">Credits</th>
              <th className="text-left p-3 font-medium text-muted-foreground hidden lg:table-cell">Progress</th>
              <th className="text-left p-3 font-medium text-muted-foreground">Date</th>
              <th className="text-right p-3 font-medium text-muted-foreground">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {filtered.map((job) => (
              <tr key={job.id} className="hover:bg-muted/30 transition-colors">
                <td className="p-3">
                  <Link to={`/dashboard/jobs/${job.id}`} className="font-medium hover:text-primary transition-colors">
                    {job.name}
                  </Link>
                </td>
                <td className="p-3"><StatusBadge status={job.status} /></td>
                <td className="p-3 hidden md:table-cell font-mono text-muted-foreground">{job.filesCount}</td>
                <td className="p-3 hidden md:table-cell font-mono text-muted-foreground">{job.creditsUsed}</td>
                <td className="p-3 hidden lg:table-cell w-32">
                  {job.status === 'processing' ? (
                    <div className="flex items-center gap-2">
                      <Progress value={job.progress} className="h-1.5 flex-1" />
                      <span className="text-xs font-mono text-muted-foreground">{job.progress}%</span>
                    </div>
                  ) : job.status === 'completed' ? (
                    <span className="text-xs text-success">100%</span>
                  ) : (
                    <span className="text-xs text-muted-foreground">—</span>
                  )}
                </td>
                <td className="p-3 text-muted-foreground text-xs">{job.createdAt}</td>
                <td className="p-3 text-right">
                  {job.status === 'completed' && (
                    <Button variant="ghost" size="sm" className="h-7 w-7 p-0">
                      <Download size={14} />
                    </Button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {filtered.length === 0 && (
          <div className="p-8 text-center text-muted-foreground text-sm">No jobs found</div>
        )}
      </div>
    </div>
  );
};

export default JobsPage;
