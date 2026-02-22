import { useState } from 'react';
import { ScanLine, Save, TestTube, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';

const OCRSettingsPage = () => {
  const [provider, setProvider] = useState('openai');
  const [model, setModel] = useState('gpt-4o');
  const [fallbackEnabled, setFallbackEnabled] = useState(true);
  const [fallbackProvider, setFallbackProvider] = useState('anthropic');

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
        <ScanLine size={24} /> OCR API Configuration
      </h1>

      {/* Primary Provider */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <h3 className="font-semibold text-sm">Primary OCR Provider</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <Label>Provider</Label>
            <Select value={provider} onValueChange={setProvider}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="openai">OpenAI</SelectItem>
                <SelectItem value="anthropic">Anthropic</SelectItem>
                <SelectItem value="google">Google Vision</SelectItem>
                <SelectItem value="azure">Azure AI</SelectItem>
                <SelectItem value="custom">Custom Endpoint</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-1.5">
            <Label>Model</Label>
            <Select value={model} onValueChange={setModel}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="gpt-4o">GPT-4o</SelectItem>
                <SelectItem value="gpt-4o-mini">GPT-4o Mini</SelectItem>
                <SelectItem value="claude-sonnet">Claude Sonnet</SelectItem>
                <SelectItem value="claude-haiku">Claude Haiku</SelectItem>
                <SelectItem value="gemini-pro">Gemini Pro</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
        {provider === 'custom' && (
          <div className="space-y-1.5">
            <Label>Custom API Endpoint</Label>
            <Input placeholder="https://your-ocr-api.com/v1/extract" />
          </div>
        )}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <Label>API Key Reference</Label>
            <Input placeholder="Secret name (e.g., OPENAI_KEY)" />
          </div>
          <div className="space-y-1.5">
            <Label>Timeout (seconds)</Label>
            <Input type="number" defaultValue="30" />
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <Label>Max Retries</Label>
            <Input type="number" defaultValue="3" />
          </div>
          <div className="space-y-1.5">
            <Label>Rate Limit (req/min)</Label>
            <Input type="number" defaultValue="60" />
          </div>
        </div>
      </div>

      {/* Fallback */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold text-sm flex items-center gap-2"><RefreshCw size={14} /> Fallback Provider</h3>
          <Switch checked={fallbackEnabled} onCheckedChange={setFallbackEnabled} />
        </div>
        {fallbackEnabled && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <Label>Fallback Provider</Label>
              <Select value={fallbackProvider} onValueChange={setFallbackProvider}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="openai">OpenAI</SelectItem>
                  <SelectItem value="anthropic">Anthropic</SelectItem>
                  <SelectItem value="google">Google Vision</SelectItem>
                  <SelectItem value="azure">Azure AI</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label>Fallback API Key Reference</Label>
              <Input placeholder="Secret name" />
            </div>
          </div>
        )}
      </div>

      {/* Processing */}
      <div className="rounded-xl border border-border bg-card p-5 space-y-4">
        <h3 className="font-semibold text-sm">Processing Settings</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="space-y-1.5">
            <Label>Output Format</Label>
            <Select defaultValue="json">
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="json">JSON</SelectItem>
                <SelectItem value="csv">CSV</SelectItem>
                <SelectItem value="both">Both</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-1.5">
            <Label>Confidence Threshold</Label>
            <Input type="number" defaultValue="0.85" step="0.05" min="0" max="1" />
          </div>
          <div className="space-y-1.5">
            <Label>Max Pages / Request</Label>
            <Input type="number" defaultValue="50" />
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex gap-3">
        <Button className="gap-2"><Save size={14} /> Save Settings</Button>
        <Button variant="secondary" className="gap-2"><TestTube size={14} /> Test Connection</Button>
      </div>
    </div>
  );
};

export default OCRSettingsPage;
