import { useState } from 'react';
import { DollarSign, Plus, Trash2, Save, Package, HardDrive } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { cn } from '@/lib/utils';

interface Plan {
  id: string;
  name: string;
  price: string;
  credits: number;
  bonus: number;
  storage: string;
  active: boolean;
}

interface TopUp {
  id: string;
  credits: number;
  price: string;
  active: boolean;
}

const defaultPlans: Plan[] = [
  { id: '1', name: 'Trial', price: '2', credits: 100, bonus: 0, storage: '50 MB', active: true },
  { id: '2', name: 'Starter', price: '10', credits: 500, bonus: 50, storage: '500 MB', active: true },
  { id: '3', name: 'Professional', price: '20', credits: 1000, bonus: 100, storage: '1 GB', active: true },
];

const defaultTopUps: TopUp[] = [
  { id: '1', credits: 50, price: '5', active: true },
  { id: '2', credits: 200, price: '18', active: true },
  { id: '3', credits: 500, price: '40', active: true },
  { id: '4', credits: 1000, price: '70', active: true },
];

const PricingAdminPage = () => {
  const [plans, setPlans] = useState<Plan[]>(defaultPlans);
  const [topUps, setTopUps] = useState<TopUp[]>(defaultTopUps);
  const [editingPlan, setEditingPlan] = useState<string | null>(null);

  const updatePlan = (id: string, field: keyof Plan, value: string | number | boolean) => {
    setPlans(plans.map(p => p.id === id ? { ...p, [field]: value } : p));
  };

  const deletePlan = (id: string) => setPlans(plans.filter(p => p.id !== id));

  const addPlan = () => {
    setPlans([...plans, { id: Date.now().toString(), name: 'New Plan', price: '0', credits: 0, bonus: 0, storage: '50 MB', active: false }]);
  };

  const updateTopUp = (id: string, field: keyof TopUp, value: string | number | boolean) => {
    setTopUps(topUps.map(t => t.id === id ? { ...t, [field]: value } : t));
  };

  const deleteTopUp = (id: string) => setTopUps(topUps.filter(t => t.id !== id));

  const addTopUp = () => {
    setTopUps([...topUps, { id: Date.now().toString(), credits: 0, price: '0', active: false }]);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
        <DollarSign size={24} /> Pricing & Plans
      </h1>

      {/* Subscription Plans */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold text-sm flex items-center gap-2"><Package size={14} /> Subscription Plans</h3>
          <Button size="sm" onClick={addPlan} className="gap-1"><Plus size={12} /> Add Plan</Button>
        </div>

        <div className="space-y-3">
          {plans.map(plan => (
            <div key={plan.id} className={cn(
              "rounded-lg border p-4 transition-colors",
              plan.active ? "border-border" : "border-border opacity-60"
            )}>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <button onClick={() => setEditingPlan(editingPlan === plan.id ? null : plan.id)} className="font-medium text-sm hover:text-primary transition-colors">
                    {plan.name}
                  </button>
                  <span className="text-xs font-mono text-muted-foreground">${plan.price}/mo</span>
                  <span className="text-xs text-muted-foreground">{plan.credits} credits</span>
                  {plan.bonus > 0 && <span className="text-[10px] px-1.5 py-0.5 rounded bg-primary/10 text-primary font-medium">+{plan.bonus} bonus</span>}
                </div>
                <div className="flex items-center gap-2">
                  <Switch checked={plan.active} onCheckedChange={v => updatePlan(plan.id, 'active', v)} />
                  <Button variant="ghost" size="sm" className="h-7 w-7 p-0 text-destructive" onClick={() => deletePlan(plan.id)}>
                    <Trash2 size={12} />
                  </Button>
                </div>
              </div>
              {editingPlan === plan.id && (
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-3 border-t border-border">
                  <div className="space-y-1">
                    <Label className="text-xs">Name</Label>
                    <Input value={plan.name} onChange={e => updatePlan(plan.id, 'name', e.target.value)} className="h-8 text-sm" />
                  </div>
                  <div className="space-y-1">
                    <Label className="text-xs">Price ($)</Label>
                    <Input value={plan.price} onChange={e => updatePlan(plan.id, 'price', e.target.value)} className="h-8 text-sm" />
                  </div>
                  <div className="space-y-1">
                    <Label className="text-xs">Credits</Label>
                    <Input type="number" value={plan.credits} onChange={e => updatePlan(plan.id, 'credits', parseInt(e.target.value) || 0)} className="h-8 text-sm" />
                  </div>
                  <div className="space-y-1">
                    <Label className="text-xs">Bonus Credits</Label>
                    <Input type="number" value={plan.bonus} onChange={e => updatePlan(plan.id, 'bonus', parseInt(e.target.value) || 0)} className="h-8 text-sm" />
                  </div>
                  <div className="space-y-1">
                    <Label className="text-xs">Storage</Label>
                    <Input value={plan.storage} onChange={e => updatePlan(plan.id, 'storage', e.target.value)} className="h-8 text-sm" />
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Top-Up Packs */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold text-sm flex items-center gap-2"><HardDrive size={14} /> Top-Up Packs</h3>
          <Button size="sm" onClick={addTopUp} className="gap-1"><Plus size={12} /> Add Pack</Button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {topUps.map(t => (
            <div key={t.id} className={cn(
              "rounded-lg border p-3 flex items-center justify-between",
              t.active ? "border-border" : "border-border opacity-60"
            )}>
              <div className="flex items-center gap-3">
                <div>
                  <Input value={t.credits} onChange={e => updateTopUp(t.id, 'credits', parseInt(e.target.value) || 0)} className="h-7 w-20 text-sm font-mono" />
                </div>
                <span className="text-xs text-muted-foreground">credits for</span>
                <div>
                  <Input value={t.price} onChange={e => updateTopUp(t.id, 'price', e.target.value)} className="h-7 w-16 text-sm font-mono" />
                </div>
              </div>
              <div className="flex items-center gap-1">
                <Switch checked={t.active} onCheckedChange={v => updateTopUp(t.id, 'active', v)} />
                <Button variant="ghost" size="sm" className="h-7 w-7 p-0 text-destructive" onClick={() => deleteTopUp(t.id)}>
                  <Trash2 size={12} />
                </Button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Global Settings */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <h3 className="font-semibold text-sm">Global Pricing Settings</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="space-y-1.5">
            <Label>Credit Per Page</Label>
            <Input type="number" defaultValue="1" />
          </div>
          <div className="space-y-1.5">
            <Label>Credit Expiry (months)</Label>
            <Input type="number" defaultValue="12" />
          </div>
          <div className="space-y-1.5">
            <Label>Free Tier Storage</Label>
            <Input defaultValue="50 MB" />
          </div>
        </div>
      </div>

      <Button className="gap-2"><Save size={14} /> Save All Changes</Button>
    </div>
  );
};

export default PricingAdminPage;
