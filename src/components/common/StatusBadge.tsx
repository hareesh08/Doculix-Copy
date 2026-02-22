import { JobStatus } from '@/types';
import { cn } from '@/lib/utils';

const statusConfig: Record<JobStatus, { label: string; className: string }> = {
  pending: { label: 'Pending', className: 'bg-muted text-muted-foreground' },
  processing: { label: 'Processing', className: 'bg-info/15 text-info' },
  completed: { label: 'Completed', className: 'bg-success/15 text-success' },
  failed: { label: 'Failed', className: 'bg-destructive/15 text-destructive' },
  cancelled: { label: 'Cancelled', className: 'bg-muted text-muted-foreground' },
};

export const StatusBadge = ({ status }: { status: JobStatus }) => {
  const config = statusConfig[status];
  return (
    <span className={cn("inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium", config.className)}>
      {status === 'processing' && (
        <span className="w-1.5 h-1.5 rounded-full bg-info mr-1.5 animate-pulse-glow" />
      )}
      {config.label}
    </span>
  );
};
