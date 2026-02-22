import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ScanLine, ArrowLeft, CreditCard, Lock, Shield, Check
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { cn } from '@/lib/utils';

const PaymentPage = () => {
  const navigate = useNavigate();
  const [selectedPlan, setSelectedPlan] = useState('starter');
  const [processing, setProcessing] = useState(false);

  const planOptions = [
    { key: 'trial', name: 'Trial', price: 1, credits: 100, bonus: 0 },
    { key: 'starter', name: 'Starter', price: 10, credits: 500, bonus: 50 },
    { key: 'professional', name: 'Professional', price: 20, credits: 1000, bonus: 100 },
  ];

  const selected = planOptions.find((p) => p.key === selectedPlan)!;

  const handlePayment = () => {
    setProcessing(true);
    setTimeout(() => {
      setProcessing(false);
      navigate('/dashboard/credits');
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Navbar */}
      <header className="sticky top-0 z-50 border-b border-border bg-background/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto flex items-center justify-between px-6 h-16">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-md gradient-primary flex items-center justify-center">
              <ScanLine size={18} className="text-primary-foreground" />
            </div>
            <span className="font-bold text-lg tracking-tight">OCR Pro</span>
          </Link>
          <div className="flex items-center gap-1 text-xs text-muted-foreground">
            <Lock size={12} /> Secure Checkout
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-6 py-12">
        <Link to="/pricing" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-8">
          <ArrowLeft size={14} /> Back to Pricing
        </Link>

        <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
          {/* Payment Form */}
          <motion.div
            className="lg:col-span-3 space-y-6"
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}
          >
            <h1 className="text-2xl font-bold tracking-tight">Complete your purchase</h1>

            {/* Plan Selection */}
            <div>
              <label className="text-sm font-medium mb-2 block">Select Plan</label>
              <div className="grid grid-cols-3 gap-3">
                {planOptions.map((plan) => (
                  <button
                    key={plan.key}
                    onClick={() => setSelectedPlan(plan.key)}
                    className={cn(
                      "rounded-lg border p-3 text-center transition-all",
                      selectedPlan === plan.key
                        ? "border-primary bg-primary/5 ring-1 ring-primary"
                        : "border-border bg-card hover:border-primary/30"
                    )}
                  >
                    <p className="font-semibold text-sm">{plan.name}</p>
                    <p className="text-lg font-bold mt-0.5">${plan.price}</p>
                    <p className="text-xs text-muted-foreground">{plan.credits} credits</p>
                  </button>
                ))}
              </div>
            </div>

            {/* Card Details */}
            <div className="space-y-4 rounded-xl border border-border bg-card p-6">
              <h3 className="font-semibold flex items-center gap-2"><CreditCard size={16} /> Payment Details</h3>
              <div>
                <label className="text-sm text-muted-foreground mb-1 block">Cardholder Name</label>
                <Input placeholder="John Doe" />
              </div>
              <div>
                <label className="text-sm text-muted-foreground mb-1 block">Card Number</label>
                <Input placeholder="4242 4242 4242 4242" className="font-mono" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm text-muted-foreground mb-1 block">Expiry Date</label>
                  <Input placeholder="MM/YY" className="font-mono" />
                </div>
                <div>
                  <label className="text-sm text-muted-foreground mb-1 block">CVC</label>
                  <Input placeholder="123" className="font-mono" />
                </div>
              </div>
              <div>
                <label className="text-sm text-muted-foreground mb-1 block">Billing Email</label>
                <Input type="email" placeholder="you@company.com" />
              </div>
            </div>

            {/* Promo Code */}
            <div className="rounded-xl border border-border bg-card p-4">
              <label className="text-sm font-medium mb-2 block">Promo / Gift Card Code</label>
              <div className="flex gap-3">
                <Input placeholder="Enter code" className="font-mono flex-1" />
                <Button variant="outline">Apply</Button>
              </div>
            </div>

            <Button
              className="w-full gap-2 text-base h-12"
              onClick={handlePayment}
              disabled={processing}
            >
              {processing ? (
                <>Processing...</>
              ) : (
                <><Lock size={14} /> Pay ${selected.price.toFixed(2)}</>
              )}
            </Button>
          </motion.div>

          {/* Order Summary */}
          <motion.div
            className="lg:col-span-2"
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: 0.1 }}
          >
            <div className="rounded-xl border border-border bg-card p-6 sticky top-24">
              <h3 className="font-bold text-lg mb-4">Order Summary</h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">{selected.name} Plan</span>
                  <span className="font-medium">${selected.price.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Credits</span>
                  <span className="font-mono">{selected.credits}</span>
                </div>
                {selected.bonus > 0 && (
                  <div className="flex justify-between text-success">
                    <span>Bonus Credits</span>
                    <span className="font-mono">+{selected.bonus}</span>
                  </div>
                )}
                <div className="border-t border-border pt-3 flex justify-between font-bold">
                  <span>Total</span>
                  <span>${selected.price.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Total Credits</span>
                  <span className="font-mono">{selected.credits + selected.bonus}</span>
                </div>
              </div>

              <div className="mt-6 space-y-2">
                {[
                  'Instant credit activation',
                  'Cancel anytime',
                  '30-day money-back guarantee',
                ].map((item) => (
                  <div key={item} className="flex items-center gap-2 text-xs text-muted-foreground">
                    <Check size={12} className="text-success" /> {item}
                  </div>
                ))}
              </div>

              <div className="mt-6 flex items-center justify-center gap-2 text-xs text-muted-foreground border-t border-border pt-4">
                <Shield size={12} /> SSL Encrypted · PCI Compliant
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export default PaymentPage;
