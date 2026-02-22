import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Sparkles } from 'lucide-react';

interface StepJobDetailsProps {
  jobName: string;
  setJobName: (name: string) => void;
}

const tips = [
  "💡 Tip: Use descriptive names like 'Invoice Batch Q1-2025' for easy search later.",
  "🚀 Pro tip: Batch similar documents together for faster processing.",
  "✨ Did you know? You can process up to 250 files in a single job!",
];

const StepJobDetails = ({ jobName, setJobName }: StepJobDetailsProps) => {
  const tip = tips[Math.floor(Date.now() / 60000) % tips.length];

  return (
    <div className="space-y-6">
      <div className="space-y-2 max-w-md">
        <Label htmlFor="jobName" className="text-sm font-medium">
          Job Name
        </Label>
        <Input
          id="jobName"
          value={jobName}
          onChange={(e) => setJobName(e.target.value)}
          placeholder="e.g., Invoice Batch Q1-2025"
          className="h-11"
          autoFocus
        />
      </div>

      <div className="flex items-start gap-3 p-4 rounded-lg bg-primary/5 border border-primary/10 max-w-md">
        <Sparkles size={16} className="text-primary mt-0.5 flex-shrink-0" />
        <p className="text-xs text-muted-foreground leading-relaxed">{tip}</p>
      </div>
    </div>
  );
};

export default StepJobDetails;
