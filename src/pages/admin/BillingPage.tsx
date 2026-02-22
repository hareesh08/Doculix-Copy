import { DollarSign, Download } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { StatCard } from '@/components/common/StatCard';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const revenueData = [
  { month: 'Jul', revenue: 4200 },
  { month: 'Aug', revenue: 5100 },
  { month: 'Sep', revenue: 4800 },
  { month: 'Oct', revenue: 6300 },
  { month: 'Nov', revenue: 7800 },
  { month: 'Dec', revenue: 12400 },
];

const BillingPage = () => (
  <div className="max-w-6xl mx-auto space-y-6">
    <div className="flex items-center justify-between">
      <h1 className="text-2xl font-bold tracking-tight">Billing & Revenue</h1>
      <Button variant="secondary" className="gap-2"><Download size={14} /> Export Report</Button>
    </div>

    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <StatCard label="Revenue (MTD)" value="$12,400" icon={<DollarSign size={16} />} change="+59%" variant="primary" />
      <StatCard label="Credits Sold" value="24,800" icon={<DollarSign size={16} />} change="+42%" />
      <StatCard label="Avg Revenue/User" value="$9.66" icon={<DollarSign size={16} />} />
    </div>

    <div className="rounded-lg border border-border bg-card p-4">
      <h3 className="text-sm font-semibold mb-4">Monthly Revenue</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={revenueData}>
            <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fontSize: 11 }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 11 }} tickFormatter={(v) => `$${v / 1000}k`} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'hsl(220, 25%, 10%)',
                border: '1px solid hsl(220, 20%, 18%)',
                borderRadius: '8px',
                fontSize: 12,
              }}
              formatter={(v: number) => [`$${v.toLocaleString()}`, 'Revenue']}
            />
            <Bar dataKey="revenue" fill="hsl(185, 70%, 42%)" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  </div>
);

export default BillingPage;
