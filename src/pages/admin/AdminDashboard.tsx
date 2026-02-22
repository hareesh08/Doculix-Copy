import { StatCard } from '@/components/common/StatCard';
import { StatusBadge } from '@/components/common/StatusBadge';
import { Users, FileText, CreditCard, Server, Activity, DollarSign } from 'lucide-react';
import { Progress } from '@/components/ui/progress';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const chartData = [
  { name: 'Mon', jobs: 12, credits: 340 },
  { name: 'Tue', jobs: 19, credits: 520 },
  { name: 'Wed', jobs: 15, credits: 410 },
  { name: 'Thu', jobs: 24, credits: 680 },
  { name: 'Fri', jobs: 22, credits: 590 },
  { name: 'Sat', jobs: 8, credits: 210 },
  { name: 'Sun', jobs: 6, credits: 180 },
];

const recentActivity = [
  { user: 'john@example.com', action: 'completed job', target: 'Invoice Batch Q4', time: '2m ago' },
  { user: 'sarah@example.com', action: 'started job', target: 'Receipt Scan', time: '5m ago' },
  { user: 'mike@example.com', action: 'purchased credits', target: '500 credits', time: '12m ago' },
  { user: 'john@example.com', action: 'uploaded files', target: '23 files', time: '18m ago' },
];

const AdminDashboard = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Admin Dashboard</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Users" value="1,284" icon={<Users size={16} />} change="+8%" />
        <StatCard label="Active Jobs" value="17" icon={<FileText size={16} />} variant="primary" />
        <StatCard label="Credits Today" value="4,520" icon={<CreditCard size={16} />} change="+23%" />
        <StatCard label="Revenue (MTD)" value="$12.4k" icon={<DollarSign size={16} />} change="+12%" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Chart */}
        <div className="lg:col-span-2 rounded-lg border border-border bg-card p-4">
          <h3 className="text-sm font-semibold mb-4">Jobs & Credits (7 days)</h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="colorCredits" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(185, 70%, 42%)" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="hsl(185, 70%, 42%)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 11 }} />
                <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'hsl(220, 25%, 10%)',
                    border: '1px solid hsl(220, 20%, 18%)',
                    borderRadius: '8px',
                    fontSize: 12,
                  }}
                />
                <Area type="monotone" dataKey="credits" stroke="hsl(185, 70%, 42%)" fill="url(#colorCredits)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* System Resources */}
        <div className="rounded-lg border border-border bg-card p-4 space-y-4">
          <h3 className="text-sm font-semibold flex items-center gap-2">
            <Server size={14} /> System Resources
          </h3>
          {[
            { label: 'CPU', value: 42 },
            { label: 'Memory', value: 67 },
            { label: 'Disk', value: 31 },
            { label: 'Queue', value: 17, max: 100 },
          ].map((m) => (
            <div key={m.label} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="text-muted-foreground">{m.label}</span>
                <span className="font-mono">{m.value}%</span>
              </div>
              <Progress value={m.value} className="h-1.5" />
            </div>
          ))}
        </div>
      </div>

      {/* Activity feed */}
      <div className="rounded-lg border border-border bg-card">
        <div className="p-4 border-b border-border">
          <h3 className="text-sm font-semibold flex items-center gap-2">
            <Activity size={14} /> Recent Activity
          </h3>
        </div>
        <div className="divide-y divide-border">
          {recentActivity.map((a, i) => (
            <div key={i} className="flex items-center justify-between p-4 text-sm">
              <div>
                <span className="font-medium">{a.user}</span>{' '}
                <span className="text-muted-foreground">{a.action}</span>{' '}
                <span className="font-medium text-primary">{a.target}</span>
              </div>
              <span className="text-xs text-muted-foreground">{a.time}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
