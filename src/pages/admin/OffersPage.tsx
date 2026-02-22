import { useState } from 'react';
import { Gift, Plus, Trash2, Zap, ToggleLeft, ToggleRight } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { cn } from '@/lib/utils';

interface Offer {
  id: string;
  title: string;
  message: string;
  discount: string;
  trigger: string;
  active: boolean;
}

const defaultOffers: Offer[] = [
  { id: '1', title: 'Welcome Bonus', message: 'Get 20% off your first credit purchase!', discount: '20%', trigger: 'first_login', active: true },
  { id: '2', title: 'Low Credits Alert', message: 'Running low? Top up now and get 50 bonus credits!', discount: '50 bonus', trigger: 'credits_below_10', active: true },
  { id: '3', title: 'Weekend Special', message: 'Weekend flash sale — 30% off all plans!', discount: '30%', trigger: 'manual', active: false },
];

const triggerOptions = [
  { value: 'first_login', label: 'First Login' },
  { value: 'credits_below_10', label: 'Credits Below 10' },
  { value: 'credits_below_50', label: 'Credits Below 50' },
  { value: 'after_job_complete', label: 'After Job Complete' },
  { value: 'idle_7_days', label: 'Idle 7 Days' },
  { value: 'manual', label: 'Manual / Scheduled' },
];

const OffersPage = () => {
  const [offers, setOffers] = useState<Offer[]>(defaultOffers);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', message: '', discount: '', trigger: 'manual' });

  const toggleOffer = (id: string) => {
    setOffers(offers.map(o => o.id === id ? { ...o, active: !o.active } : o));
  };

  const deleteOffer = (id: string) => {
    setOffers(offers.filter(o => o.id !== id));
  };

  const addOffer = () => {
    if (!form.title.trim()) return;
    setOffers([...offers, { ...form, id: Date.now().toString(), active: true }]);
    setForm({ title: '', message: '', discount: '', trigger: 'manual' });
    setShowForm(false);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
          <Gift size={24} /> Promotional Offers
        </h1>
        <Button onClick={() => setShowForm(!showForm)} className="gap-2">
          <Plus size={14} /> New Offer
        </Button>
      </div>

      {/* New offer form */}
      {showForm && (
        <div className="rounded-xl border border-primary/20 bg-card p-5 space-y-4">
          <h3 className="font-semibold text-sm flex items-center gap-2"><Zap size={14} /> Create Offer</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <Label>Title</Label>
              <Input value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} placeholder="e.g., Flash Sale" />
            </div>
            <div className="space-y-1.5">
              <Label>Discount / Bonus</Label>
              <Input value={form.discount} onChange={e => setForm({ ...form, discount: e.target.value })} placeholder="e.g., 20% or 50 bonus" />
            </div>
          </div>
          <div className="space-y-1.5">
            <Label>Message</Label>
            <Textarea value={form.message} onChange={e => setForm({ ...form, message: e.target.value })} placeholder="Message shown to users..." rows={2} />
          </div>
          <div className="space-y-1.5 max-w-xs">
            <Label>Trigger Condition</Label>
            <Select value={form.trigger} onValueChange={v => setForm({ ...form, trigger: v })}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {triggerOptions.map(t => <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
          <div className="flex gap-2">
            <Button onClick={addOffer}>Create Offer</Button>
            <Button variant="ghost" onClick={() => setShowForm(false)}>Cancel</Button>
          </div>
        </div>
      )}

      {/* Offers list */}
      <div className="space-y-3">
        {offers.map(offer => (
          <div key={offer.id} className={cn(
            "rounded-xl border bg-card p-4 transition-colors",
            offer.active ? "border-border" : "border-border opacity-60"
          )}>
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1 flex-wrap">
                  <h3 className="font-medium text-sm">{offer.title}</h3>
                  <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-primary/10 text-primary font-medium">
                    {offer.discount}
                  </span>
                  <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-muted text-muted-foreground font-medium">
                    {triggerOptions.find(t => t.value === offer.trigger)?.label}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground">{offer.message}</p>
              </div>
              <div className="flex items-center gap-1 shrink-0">
                <button onClick={() => toggleOffer(offer.id)} className="p-1.5 rounded-md hover:bg-muted transition-colors">
                  {offer.active
                    ? <ToggleRight size={20} className="text-primary" />
                    : <ToggleLeft size={20} className="text-muted-foreground" />
                  }
                </button>
                <Button variant="ghost" size="sm" className="h-8 w-8 p-0 text-destructive" onClick={() => deleteOffer(offer.id)}>
                  <Trash2 size={14} />
                </Button>
              </div>
            </div>
          </div>
        ))}
        {offers.length === 0 && (
          <div className="text-center py-12 text-muted-foreground text-sm">No offers configured yet.</div>
        )}
      </div>
    </div>
  );
};

export default OffersPage;
