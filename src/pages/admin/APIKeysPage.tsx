import { Key, Plus, Eye, EyeOff, Trash2, TestTube } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useState } from 'react';

const mockKeys = [
  { id: '1', name: 'OpenAI Production', provider: 'OpenAI', key: 'sk-...abc123', usageToday: 342, active: true },
  { id: '2', name: 'Anthropic Main', provider: 'Anthropic', key: 'sk-ant-...def456', usageToday: 128, active: true },
  { id: '3', name: 'OpenAI Fallback', provider: 'OpenAI', key: 'sk-...ghi789', usageToday: 0, active: false },
];

const APIKeysPage = () => {
  const [showKey, setShowKey] = useState<string | null>(null);

  return (
    <div className="max-w-4xl mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Key size={24} /> API Keys</h1>
        <Button className="gap-2"><Plus size={14} /> Add Key</Button>
      </div>

      <div className="space-y-3">
        {mockKeys.map((k) => (
          <div key={k.id} className="rounded-lg border border-border bg-card p-4">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-medium text-sm">{k.name}</h3>
                  <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-muted text-muted-foreground font-medium">
                    {k.provider}
                  </span>
                  {!k.active && (
                    <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-destructive/15 text-destructive font-medium">
                      Inactive
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-2 mt-2">
                  <code className="text-xs bg-muted px-2 py-1 rounded font-mono text-muted-foreground">
                    {showKey === k.id ? 'sk-full-key-would-be-here' : k.key}
                  </code>
                  <button onClick={() => setShowKey(showKey === k.id ? null : k.id)} className="text-muted-foreground hover:text-foreground">
                    {showKey === k.id ? <EyeOff size={14} /> : <Eye size={14} />}
                  </button>
                </div>
                <p className="text-xs text-muted-foreground mt-1">Usage today: <span className="font-mono">{k.usageToday}</span> requests</p>
              </div>
              <div className="flex gap-1">
                <Button variant="ghost" size="sm" className="h-8 gap-1 text-xs"><TestTube size={12} /> Test</Button>
                <Button variant="ghost" size="sm" className="h-8 w-8 p-0 text-destructive"><Trash2 size={14} /></Button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default APIKeysPage;
