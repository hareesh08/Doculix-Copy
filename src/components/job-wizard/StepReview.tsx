import { FileText, Files, Layers, Zap, Tag } from 'lucide-react';

interface StepReviewProps {
  jobName: string;
  fileCount: number;
  totalPages: number;
  selectedKeywords: string[];
}

const quotes = [
  { text: "Data is the new oil. Let us refine it for you.", author: "Your AI Assistant" },
  { text: "Every document tells a story. We help you read them all at once.", author: "DocuVision" },
  { text: "Accuracy isn't a goal — it's a standard.", author: "Our Promise" },
  { text: "Time saved is money earned. You're making a smart move.", author: "The Team" },
  { text: "Great things start with a single upload.", author: "Us, right now" },
];

const StepReview = ({ jobName, fileCount, totalPages, selectedKeywords }: StepReviewProps) => {
  const quote = quotes[Math.floor(Date.now() / 30000) % quotes.length];

  return (
    <div className="space-y-6">
      {/* Quote */}
      <div className="p-4 rounded-lg bg-primary/5 border border-primary/10">
        <p className="text-sm italic text-foreground/80">"{quote.text}"</p>
        <p className="text-xs text-muted-foreground mt-1">— {quote.author}</p>
      </div>

      {/* Summary grid */}
      <div className="grid grid-cols-2 gap-3 sm:gap-4">
        <SummaryCard icon={<FileText size={16} />} label="Job Name" value={jobName} />
        <SummaryCard icon={<Files size={16} />} label="Files" value={String(fileCount)} mono />
        <SummaryCard icon={<Layers size={16} />} label="Est. Pages" value={String(totalPages)} mono />
        <SummaryCard
          icon={<Zap size={16} />}
          label="Credit Cost"
          value={`${totalPages} credits`}
          mono
          highlight
        />
      </div>

      {/* Keywords */}
      <div className="space-y-2">
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Tag size={12} />
          <span>Keywords ({selectedKeywords.length})</span>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {selectedKeywords.map((kw) => (
            <span
              key={kw}
              className="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-xs font-mono border border-primary/20"
            >
              {kw}
            </span>
          ))}
        </div>
      </div>

      {/* Encouragement */}
      <p className="text-xs text-muted-foreground text-center pt-2">
        🎉 You're all set! Hit <strong>Start Processing</strong> to begin extraction.
      </p>
    </div>
  );
};

const SummaryCard = ({
  icon,
  label,
  value,
  mono,
  highlight,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  mono?: boolean;
  highlight?: boolean;
}) => (
  <div className="p-3 rounded-lg border border-border bg-muted/30 space-y-1">
    <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
      {icon}
      <span>{label}</span>
    </div>
    <p className={`text-sm font-medium ${mono ? 'font-mono' : ''} ${highlight ? 'text-primary' : ''}`}>
      {value}
    </p>
  </div>
);

export default StepReview;
