import { Settings } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const ConfigPage = () => (
  <div className="max-w-2xl mx-auto space-y-6">
    <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Settings size={24} /> System Configuration</h1>

    <div className="rounded-lg border border-border bg-card p-6 space-y-4">
      <h3 className="font-semibold text-sm">Processing Limits</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="space-y-1.5">
          <Label>Max Files Per Job</Label>
          <Input type="number" defaultValue="250" />
        </div>
        <div className="space-y-1.5">
          <Label>Credit Per Page</Label>
          <Input type="number" defaultValue="1" />
        </div>
        <div className="space-y-1.5">
          <Label>Storage Limit (GB)</Label>
          <Input type="number" defaultValue="10" />
        </div>
        <div className="space-y-1.5">
          <Label>Concurrent Jobs Limit</Label>
          <Input type="number" defaultValue="5" />
        </div>
      </div>
      <Button>Save Configuration</Button>
    </div>
  </div>
);

export default ConfigPage;
