import { Check, ChevronRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface StepIndicatorProps {
  steps: string[];
  currentStep: number;
  onStepClick: (step: number) => void;
}

const StepIndicator = ({ steps, currentStep, onStepClick }: StepIndicatorProps) => (
  <div className="flex items-center gap-1 sm:gap-2 flex-wrap">
    {steps.map((s, i) => (
      <div key={s} className="flex items-center gap-1 sm:gap-2">
        <button
          onClick={() => i < currentStep && onStepClick(i)}
          className={cn(
            "flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 rounded-full text-xs font-medium transition-all duration-200",
            i === currentStep
              ? "bg-primary text-primary-foreground shadow-sm"
              : i < currentStep
              ? "bg-success/15 text-success hover:bg-success/20 cursor-pointer"
              : "bg-muted text-muted-foreground"
          )}
          disabled={i > currentStep}
        >
          {i < currentStep ? <Check size={12} /> : <span className="font-mono">{i + 1}</span>}
          <span className="hidden sm:inline">{s}</span>
        </button>
        {i < steps.length - 1 && (
          <ChevronRight size={14} className="text-muted-foreground/50" />
        )}
      </div>
    ))}
  </div>
);

export default StepIndicator;
