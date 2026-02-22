import { Server } from 'lucide-react';
import { Progress } from '@/components/ui/progress';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const cpuData = Array.from({ length: 20 }, (_, i) => ({ t: i, v: 30 + Math.random() * 40 }));
const memData = Array.from({ length: 20 }, (_, i) => ({ t: i, v: 55 + Math.random() * 20 }));

const ResourcesPage = () => (
  <div className="max-w-6xl mx-auto space-y-6">
    <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Server size={24} /> Resources</h1>

    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {[
        { label: 'CPU Usage', data: cpuData, color: 'hsl(185, 70%, 42%)', value: 42 },
        { label: 'Memory Usage', data: memData, color: 'hsl(38, 92%, 50%)', value: 67 },
      ].map((metric) => (
        <div key={metric.label} className="rounded-lg border border-border bg-card p-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-semibold">{metric.label}</h3>
            <span className="font-mono text-sm">{metric.value}%</span>
          </div>
          <Progress value={metric.value} className="h-1.5 mb-4" />
          <div className="h-32">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={metric.data}>
                <defs>
                  <linearGradient id={`grad-${metric.label}`} x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={metric.color} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={metric.color} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="t" hide />
                <YAxis hide domain={[0, 100]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'hsl(220, 25%, 10%)',
                    border: '1px solid hsl(220, 20%, 18%)',
                    borderRadius: '8px',
                    fontSize: 12,
                  }}
                  formatter={(v: number) => [`${v.toFixed(0)}%`, metric.label]}
                />
                <Area type="monotone" dataKey="v" stroke={metric.color} fill={`url(#grad-${metric.label})`} strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      ))}
    </div>

    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
      {[
        { label: 'Disk Usage', value: '31%', sub: '31 GB / 100 GB' },
        { label: 'Network I/O', value: '2.4 MB/s', sub: 'In: 1.8 / Out: 0.6' },
        { label: 'DB Connections', value: '12 / 50', sub: 'Active pool' },
        { label: 'Queue Length', value: '3', sub: '1 processing' },
      ].map((s) => (
        <div key={s.label} className="rounded-lg border border-border bg-card p-4">
          <p className="text-xs text-muted-foreground mb-1">{s.label}</p>
          <p className="text-lg font-bold font-mono">{s.value}</p>
          <p className="text-[10px] text-muted-foreground">{s.sub}</p>
        </div>
      ))}
    </div>
  </div>
);

export default ResourcesPage;
