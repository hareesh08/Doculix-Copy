import { useEffect, useState } from 'react';
import { X, Gift } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

const offers = [
  { title: "🔥 Flash Deal!", message: "Get 20% bonus credits on your next top-up. Use code FLASH20", code: "FLASH20" },
  { title: "🎁 Special Offer!", message: "Buy 500 credits and get 100 bonus credits free!", code: "BONUS100" },
  { title: "⚡ Limited Time!", message: "First-time users get 50 extra credits. Claim now!", code: "WELCOME50" },
];

const OfferToast = () => {
  const [visible, setVisible] = useState(false);
  const [offer, setOffer] = useState(offers[0]);

  useEffect(() => {
    // Simulate admin-triggered offer after a delay
    const timer = setTimeout(() => {
      setOffer(offers[Math.floor(Math.random() * offers.length)]);
      setVisible(true);
    }, 8000);

    return () => clearTimeout(timer);
  }, []);

  if (!visible) return null;

  return (
    <div className={cn(
      "fixed bottom-4 right-4 z-50 max-w-sm w-full animate-in slide-in-from-bottom-5 fade-in duration-300",
      "p-4 rounded-xl border border-primary/20 bg-card shadow-lg"
    )}>
      <button
        onClick={() => setVisible(false)}
        className="absolute top-2 right-2 text-muted-foreground hover:text-foreground"
      >
        <X size={14} />
      </button>
      <div className="flex items-start gap-3">
        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
          <Gift size={16} className="text-primary" />
        </div>
        <div className="space-y-1.5 min-w-0">
          <p className="text-sm font-semibold">{offer.title}</p>
          <p className="text-xs text-muted-foreground">{offer.message}</p>
          <div className="flex items-center gap-2 pt-1">
            <code className="text-xs font-mono bg-primary/10 text-primary px-2 py-0.5 rounded">
              {offer.code}
            </code>
            <Button
              size="sm"
              variant="ghost"
              className="h-6 text-xs text-primary hover:text-primary"
              onClick={() => {
                navigator.clipboard.writeText(offer.code);
                setVisible(false);
              }}
            >
              Copy & Close
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OfferToast;
