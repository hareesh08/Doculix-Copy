import { Mail, Send } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

const SMTPPage = () => (
  <div className="max-w-2xl mx-auto space-y-6">
    <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Mail size={24} /> SMTP Configuration</h1>

    <div className="rounded-lg border border-border bg-card p-6 space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="space-y-1.5">
          <Label>SMTP Host</Label>
          <Input placeholder="smtp.example.com" defaultValue="smtp.gmail.com" />
        </div>
        <div className="space-y-1.5">
          <Label>Port</Label>
          <Input placeholder="587" defaultValue="587" />
        </div>
        <div className="space-y-1.5">
          <Label>Username</Label>
          <Input placeholder="user@example.com" defaultValue="noreply@ocrpro.com" />
        </div>
        <div className="space-y-1.5">
          <Label>Password</Label>
          <Input type="password" placeholder="••••••••" defaultValue="password" />
        </div>
        <div className="space-y-1.5">
          <Label>From Name</Label>
          <Input defaultValue="Doculix" />
        </div>
        <div className="space-y-1.5">
          <Label>From Email</Label>
          <Input defaultValue="noreply@ocrpro.com" />
        </div>
      </div>
      <div className="flex gap-2">
        <Button>Save Settings</Button>
        <Button variant="secondary" className="gap-2"><Send size={14} /> Send Test Email</Button>
      </div>
    </div>
  </div>
);

export default SMTPPage;
