import { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { X, Plus, Tag } from 'lucide-react';
import { cn } from '@/lib/utils';

interface StepKeywordsProps {
  selectedKeywords: string[];
  setSelectedKeywords: (keywords: string[]) => void;
}

const tagColors = [
  'bg-rose-500/15 text-rose-600 border-rose-500/25 dark:text-rose-400',
  'bg-amber-500/15 text-amber-600 border-amber-500/25 dark:text-amber-400',
  'bg-emerald-500/15 text-emerald-600 border-emerald-500/25 dark:text-emerald-400',
  'bg-sky-500/15 text-sky-600 border-sky-500/25 dark:text-sky-400',
  'bg-violet-500/15 text-violet-600 border-violet-500/25 dark:text-violet-400',
  'bg-pink-500/15 text-pink-600 border-pink-500/25 dark:text-pink-400',
  'bg-teal-500/15 text-teal-600 border-teal-500/25 dark:text-teal-400',
  'bg-orange-500/15 text-orange-600 border-orange-500/25 dark:text-orange-400',
  'bg-indigo-500/15 text-indigo-600 border-indigo-500/25 dark:text-indigo-400',
  'bg-cyan-500/15 text-cyan-600 border-cyan-500/25 dark:text-cyan-400',
];

const chipColors = [
  'hover:bg-rose-500/10 hover:text-rose-600 hover:border-rose-500/30',
  'hover:bg-amber-500/10 hover:text-amber-600 hover:border-amber-500/30',
  'hover:bg-emerald-500/10 hover:text-emerald-600 hover:border-emerald-500/30',
  'hover:bg-sky-500/10 hover:text-sky-600 hover:border-sky-500/30',
  'hover:bg-violet-500/10 hover:text-violet-600 hover:border-violet-500/30',
  'hover:bg-pink-500/10 hover:text-pink-600 hover:border-pink-500/30',
  'hover:bg-teal-500/10 hover:text-teal-600 hover:border-teal-500/30',
  'hover:bg-orange-500/10 hover:text-orange-600 hover:border-orange-500/30',
  'hover:bg-indigo-500/10 hover:text-indigo-600 hover:border-indigo-500/30',
  'hover:bg-cyan-500/10 hover:text-cyan-600 hover:border-cyan-500/30',
];

const selectedChipColors = [
  'bg-rose-500 text-white border-rose-500 shadow-rose-500/25',
  'bg-amber-500 text-white border-amber-500 shadow-amber-500/25',
  'bg-emerald-500 text-white border-emerald-500 shadow-emerald-500/25',
  'bg-sky-500 text-white border-sky-500 shadow-sky-500/25',
  'bg-violet-500 text-white border-violet-500 shadow-violet-500/25',
  'bg-pink-500 text-white border-pink-500 shadow-pink-500/25',
  'bg-teal-500 text-white border-teal-500 shadow-teal-500/25',
  'bg-orange-500 text-white border-orange-500 shadow-orange-500/25',
  'bg-indigo-500 text-white border-indigo-500 shadow-indigo-500/25',
  'bg-cyan-500 text-white border-cyan-500 shadow-cyan-500/25',
];

const predefinedKeywords = [
  'invoice_no', 'date', 'total', 'subtotal', 'tax', 'vendor',
  'address', 'phone', 'email', 'item_name', 'quantity', 'unit_price',
  'tracking_no', 'po_number', 'due_date', 'payment_terms',
];

const getColorIndex = (kw: string) => {
  let hash = 0;
  for (let i = 0; i < kw.length; i++) hash = kw.charCodeAt(i) + ((hash << 5) - hash);
  return Math.abs(hash) % tagColors.length;
};

const StepKeywords = ({ selectedKeywords, setSelectedKeywords }: StepKeywordsProps) => {
  const [customKeyword, setCustomKeyword] = useState('');

  const toggleKeyword = (kw: string) => {
    setSelectedKeywords(
      selectedKeywords.includes(kw)
        ? selectedKeywords.filter((k) => k !== kw)
        : [...selectedKeywords, kw]
    );
  };

  const addCustom = () => {
    const trimmed = customKeyword.trim().toLowerCase().replace(/\s+/g, '_');
    if (trimmed && !selectedKeywords.includes(trimmed)) {
      setSelectedKeywords([...selectedKeywords, trimmed]);
      setCustomKeyword('');
    }
  };

  const removeKeyword = (kw: string) => {
    setSelectedKeywords(selectedKeywords.filter((k) => k !== kw));
  };

  return (
    <div className="space-y-5">
      {/* Selected tags */}
      {selectedKeywords.length > 0 && (
        <div className="space-y-2">
          <Label className="text-xs text-muted-foreground flex items-center gap-1.5">
            <Tag size={12} />
            Selected ({selectedKeywords.length})
          </Label>
          <div className="flex flex-wrap gap-2">
            {selectedKeywords.map((kw) => {
              const ci = getColorIndex(kw);
              return (
                <span
                  key={kw}
                  className={cn(
                    "inline-flex items-center gap-1.5 pl-2.5 pr-1.5 py-1 rounded-full text-xs font-mono border transition-all duration-200",
                    tagColors[ci]
                  )}
                >
                  {kw}
                  <button
                    onClick={() => removeKeyword(kw)}
                    className="hover:bg-black/10 dark:hover:bg-white/10 rounded-full p-0.5 transition-colors"
                  >
                    <X size={10} />
                  </button>
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* Predefined */}
      <div className="space-y-2">
        <Label className="text-xs text-muted-foreground">Common keywords</Label>
        <div className="flex flex-wrap gap-1.5">
          {predefinedKeywords.map((kw, i) => {
            const isSelected = selectedKeywords.includes(kw);
            const ci = i % chipColors.length;
            return (
              <button
                key={kw}
                onClick={() => toggleKeyword(kw)}
                className={cn(
                  "px-2.5 py-1 rounded-full text-xs font-mono border transition-all duration-200",
                  isSelected
                    ? cn(selectedChipColors[ci], "shadow-sm")
                    : cn("bg-muted/50 text-muted-foreground border-border", chipColors[ci])
                )}
              >
                {kw}
              </button>
            );
          })}
        </div>
      </div>

      {/* Custom */}
      <div className="space-y-2">
        <Label className="text-xs text-muted-foreground">Custom keyword</Label>
        <div className="flex gap-2 max-w-xs">
          <Input
            value={customKeyword}
            onChange={(e) => setCustomKeyword(e.target.value)}
            placeholder="e.g., company_name"
            className="h-9 font-mono text-sm"
            onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addCustom())}
          />
          <Button variant="secondary" size="sm" onClick={addCustom} className="gap-1 flex-shrink-0">
            <Plus size={14} /> Add
          </Button>
        </div>
      </div>
    </div>
  );
};

export default StepKeywords;
