import { useParams, Link } from 'react-router-dom';
import { useJobsStore } from '@/store';
import { StatusBadge } from '@/components/common/StatusBadge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { ArrowLeft, Download, XCircle } from 'lucide-react';

const JobDetailsPage = () => {
  const { id } = useParams();
  const job = useJobsStore((s) => s.getJob(id || ''));

  if (!job) {
    return (
      <div className="text-center py-16">
        <p className="text-muted-foreground">Job not found</p>
        <Link to="/dashboard/jobs" className="text-primary text-sm hover:underline mt-2 inline-block">
          Back to jobs
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <Link to="/dashboard/jobs" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
        <ArrowLeft size={14} /> Back to jobs
      </Link>

      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <h1 className="text-2xl font-bold">{job.name}</h1>
            <StatusBadge status={job.status} />
          </div>
          <p className="text-sm text-muted-foreground">Created {job.createdAt}</p>
        </div>
        <div className="flex gap-2">
          {job.status === 'completed' && (
            <Button className="gap-2"><Download size={14} /> Download Results</Button>
          )}
          {(job.status === 'processing' || job.status === 'pending') && (
            <Button variant="destructive" className="gap-2"><XCircle size={14} /> Cancel</Button>
          )}
        </div>
      </div>

      {job.status === 'processing' && (
        <div className="rounded-lg border border-primary/30 bg-primary/5 p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium">Processing…</span>
            <span className="text-sm font-mono text-primary">{job.progress}%</span>
          </div>
          <Progress value={job.progress} className="h-2" />
          {job.eta && <p className="text-xs text-muted-foreground mt-2">ETA: {job.eta}</p>}
        </div>
      )}

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[
          { label: 'Files', value: job.filesCount },
          { label: 'Pages', value: job.pagesCount },
          { label: 'Credits Used', value: job.creditsUsed },
          { label: 'Keywords', value: job.keywords.length },
        ].map((stat) => (
          <div key={stat.label} className="rounded-lg border border-border bg-card p-3">
            <p className="text-xs text-muted-foreground mb-1">{stat.label}</p>
            <p className="text-lg font-bold font-mono">{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="rounded-lg border border-border bg-card p-4">
        <h3 className="text-sm font-semibold mb-3">Keywords</h3>
        <div className="flex flex-wrap gap-1.5">
          {job.keywords.map((kw) => (
            <span key={kw} className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-mono">
              {kw}
            </span>
          ))}
        </div>
      </div>

      {job.status === 'completed' && (
        <div className="rounded-lg border border-border bg-card p-4">
          <h3 className="text-sm font-semibold mb-3">Extracted Data Preview</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left p-2 text-muted-foreground font-medium">File</th>
                  {job.keywords.map((kw) => (
                    <th key={kw} className="text-left p-2 text-muted-foreground font-medium font-mono text-xs">{kw}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr className="border-b border-border">
                  <td className="p-2 text-xs">document_001.pdf</td>
                  {job.keywords.map((kw) => (
                    <td key={kw} className="p-2 text-xs font-mono text-muted-foreground">—</td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
          <p className="text-xs text-muted-foreground mt-3">Download the full results for complete data.</p>
        </div>
      )}
    </div>
  );
};

export default JobDetailsPage;
