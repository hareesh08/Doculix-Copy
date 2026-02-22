import { Activity, Pause, Play, Trash2 } from 'lucide-react';
import { StatusBadge } from '@/components/common/StatusBadge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';

const queueItems = [
  { id: '1', name: 'Receipt Scan Dec', user: 'sarah@example.com', status: 'processing' as const, progress: 51, priority: 'high', eta: '~4 min' },
  { id: '2', name: 'Contract Analysis', user: 'john@example.com', status: 'pending' as const, progress: 0, priority: 'normal', eta: '~12 min' },
  { id: '3', name: 'Batch Export Q3', user: 'mike@example.com', status: 'pending' as const, progress: 0, priority: 'low', eta: '~20 min' },
];

const QueuePage = () => (
  <div className="max-w-6xl mx-auto space-y-4">
    <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Activity size={24} /> Process Queue</h1>

    <div className="grid grid-cols-3 gap-4">
      <div className="rounded-lg border border-border bg-card p-4 text-center">
        <p className="text-2xl font-bold font-mono text-primary">3</p>
        <p className="text-xs text-muted-foreground">In Queue</p>
      </div>
      <div className="rounded-lg border border-border bg-card p-4 text-center">
        <p className="text-2xl font-bold font-mono">1</p>
        <p className="text-xs text-muted-foreground">Processing</p>
      </div>
      <div className="rounded-lg border border-border bg-card p-4 text-center">
        <p className="text-2xl font-bold font-mono text-success">47</p>
        <p className="text-xs text-muted-foreground">Completed Today</p>
      </div>
    </div>

    <div className="rounded-lg border border-border bg-card overflow-hidden">
      <div className="divide-y divide-border">
        {queueItems.map((item) => (
          <div key={item.id} className="p-4 flex items-center gap-4">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <span className="font-medium text-sm">{item.name}</span>
                <StatusBadge status={item.status} />
                <span className={`text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded font-medium ${
                  item.priority === 'high' ? 'bg-warning/15 text-warning' : 'bg-muted text-muted-foreground'
                }`}>
                  {item.priority}
                </span>
              </div>
              <p className="text-xs text-muted-foreground">{item.user} • ETA: {item.eta}</p>
              {item.status === 'processing' && (
                <div className="mt-2 w-48">
                  <Progress value={item.progress} className="h-1.5" />
                </div>
              )}
            </div>
            <div className="flex gap-1">
              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                {item.status === 'processing' ? <Pause size={14} /> : <Play size={14} />}
              </Button>
              <Button variant="ghost" size="sm" className="h-8 w-8 p-0 text-destructive"><Trash2 size={14} /></Button>
            </div>
          </div>
        ))}
      </div>
    </div>
  </div>
);

export default QueuePage;
