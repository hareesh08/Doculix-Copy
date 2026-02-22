import { cn } from '@/lib/utils';

interface StatCardProps {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  change?: string;
  variant?: 'default' | 'primary';
}

export const StatCard = ({ label, value, icon, change, variant = 'default' }: StatCardProps) => (
  <div className={cn(
    "rounded-lg border p-4 flex flex-col gap-2",
    variant === 'primary' ? "border-primary/30 bg-primary/5" : "border-border bg-card"
  )}>
    <div className="flex items-center justify-between">
      <span className="text-xs font-medium text-muted-foreground uppercase tracking-wide">{label}</span>
      <span className="text-muted-foreground">{icon}</span>
    </div>
    <div className="flex items-end gap-2">
      <span className="text-2xl font-bold tracking-tight font-mono">{value}</span>
      {change && (
        <span className={cn(
          "text-xs font-medium mb-0.5",
          change.startsWith('+') ? "text-success" : "text-destructive"
        )}>
          {change}
        </span>
      )}
    </div>
  </div>
);
