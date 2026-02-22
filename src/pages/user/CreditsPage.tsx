import { useCreditsStore } from '@/store';
import { CreditCard, ArrowUpRight, ArrowDownRight, RefreshCcw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { StatCard } from '@/components/common/StatCard';

const CreditsPage = () => {
  const { balance, transactions } = useCreditsStore();

  const totalPurchased = transactions.filter(t => t.type === 'purchase').reduce((sum, t) => sum + t.amount, 0);
  const totalUsed = transactions.filter(t => t.type === 'usage').reduce((sum, t) => sum + Math.abs(t.amount), 0);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Credits</h1>
        <Button className="gap-2"><CreditCard size={16} /> Purchase Credits</Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard label="Current Balance" value={balance.toLocaleString()} icon={<CreditCard size={16} />} variant="primary" />
        <StatCard label="Total Purchased" value={totalPurchased.toLocaleString()} icon={<ArrowUpRight size={16} />} />
        <StatCard label="Total Used" value={totalUsed.toLocaleString()} icon={<ArrowDownRight size={16} />} />
      </div>

      <div className="rounded-lg border border-border bg-card overflow-hidden">
        <div className="p-4 border-b border-border">
          <h2 className="text-sm font-semibold">Transaction History</h2>
        </div>
        <div className="divide-y divide-border">
          {transactions.map((tx) => (
            <div key={tx.id} className="flex items-center justify-between p-4">
              <div className="flex items-center gap-3">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                  tx.type === 'purchase' ? 'bg-success/15 text-success' :
                  tx.type === 'refund' ? 'bg-info/15 text-info' :
                  'bg-muted text-muted-foreground'
                }`}>
                  {tx.type === 'purchase' ? <ArrowUpRight size={14} /> :
                   tx.type === 'refund' ? <RefreshCcw size={14} /> :
                   <ArrowDownRight size={14} />}
                </div>
                <div>
                  <p className="text-sm font-medium">{tx.description}</p>
                  <p className="text-xs text-muted-foreground">{tx.createdAt}</p>
                </div>
              </div>
              <span className={`font-mono font-semibold text-sm ${tx.amount > 0 ? 'text-success' : 'text-foreground'}`}>
                {tx.amount > 0 ? '+' : ''}{tx.amount}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default CreditsPage;
