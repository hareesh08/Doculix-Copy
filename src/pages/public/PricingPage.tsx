import { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  FileText, ArrowRight, Check, Zap, Gift, CreditCard,
  Plus, Sparkles, Building2, ArrowUpRight
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { cn } from '@/lib/utils';

const fadeUp = {
  hidden: { opacity: 0, y: 20 },
  visible: (i: number) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.08, duration: 0.4, ease: [0, 0, 0.2, 1] as const }
  })
};

const plans = [
  {
    name: 'Trial',
    price: '$2',
    period: 'one-time',
    credits: 100,
    bonus: 0,
    highlight: false,
    features: ['100 credits', '1 credit per page', 'All file formats', 'JSON/CSV export', 'Email support'],
  },
  {
    name: 'Starter',
    price: '$10',
    period: '/mo',
    credits: 500,
    bonus: 50,
    highlight: true,
    features: ['500 + 50 bonus credits', 'Priority processing', 'API access', 'Webhooks', 'Chat support'],
  },
  {
    name: 'Professional',
    price: '$20',
    period: '/mo',
    credits: 1000,
    bonus: 100,
    highlight: false,
    features: ['1,000 + 100 bonus credits', 'Dedicated queue', 'Custom templates', 'Advanced analytics', 'Priority support'],
  },
  {
    name: 'Enterprise',
    price: 'Custom',
    period: '',
    credits: 0,
    bonus: 0,
    highlight: false,
    features: ['Unlimited credits', 'Custom SLA', 'On-prem deployment', 'SSO & SAML', 'Dedicated account manager'],
  },
];

const topUpOptions = [
  { credits: 50, price: '$5', perCredit: '$0.10' },
  { credits: 200, price: '$18', perCredit: '$0.09' },
  { credits: 500, price: '$40', perCredit: '$0.08' },
  { credits: 1000, price: '$70', perCredit: '$0.07' },
];

const PricingPage = () => {
  const [giftCode, setGiftCode] = useState('');
  const [activeTab, setActiveTab] = useState<'plans' | 'topup' | 'gift'>('plans');

  return (
    <div className="min-h-screen bg-background">
      {/* Navbar */}
      <header className="sticky top-0 z-50 border-b border-border bg-background/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto flex items-center justify-between px-6 h-16">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm">
              <FileText size={16} className="text-primary-foreground" />
            </div>
            <span className="font-bold text-lg tracking-tight font-display">Doculix</span>
          </Link>
          <div className="flex items-center gap-3">
            <Link to="/login"><Button variant="ghost" size="sm">Sign In</Button></Link>
            <Link to="/register"><Button size="sm">Get Started</Button></Link>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-16">
        {/* Header */}
        <motion.div className="text-center mb-12" initial="hidden" animate="visible" variants={fadeUp} custom={0}>
          <h1 className="text-4xl font-extrabold tracking-tight mb-3">Simple, transparent pricing</h1>
          <p className="text-lg text-muted-foreground">1 credit = 1 page. No hidden fees. Pay as you grow.</p>
        </motion.div>

        {/* Tabs */}
        <div className="flex items-center justify-center gap-1 mb-12 bg-muted rounded-lg p-1 max-w-md mx-auto">
          {[
            { key: 'plans' as const, label: 'Plans', icon: <Sparkles size={14} /> },
            { key: 'topup' as const, label: 'Top Up', icon: <Plus size={14} /> },
            { key: 'gift' as const, label: 'Gift & Redeem', icon: <Gift size={14} /> },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={cn(
                "flex-1 flex items-center justify-center gap-1.5 px-4 py-2 rounded-md text-sm font-medium transition-colors",
                activeTab === tab.key
                  ? "bg-card text-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground"
              )}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>

        {/* Plans */}
        {activeTab === 'plans' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {plans.map((plan, i) => (
              <motion.div
                key={plan.name}
                className={cn(
                  "rounded-xl border p-6 flex flex-col relative",
                  plan.highlight
                    ? "border-primary bg-card shadow-lg shadow-primary/5"
                    : "border-border bg-card"
                )}
                initial="hidden" animate="visible" variants={fadeUp} custom={i + 1}
              >
                {plan.highlight && (
                  <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-primary text-primary-foreground text-xs font-semibold px-3 py-1 rounded-full">
                    Most Popular
                  </span>
                )}
                <h3 className="font-bold text-lg mb-1">{plan.name}</h3>
                <div className="flex items-baseline gap-1 mb-4">
                  <span className="text-3xl font-extrabold">{plan.price}</span>
                  {plan.period && <span className="text-sm text-muted-foreground">{plan.period}</span>}
                </div>
                {plan.bonus > 0 && (
                  <span className="inline-flex items-center gap-1 text-xs font-medium text-success bg-success/10 px-2 py-0.5 rounded-full mb-4 w-fit">
                    <Zap size={10} /> +{plan.bonus} bonus credits
                  </span>
                )}
                <ul className="space-y-2.5 mb-6 flex-1">
                  {plan.features.map((f) => (
                    <li key={f} className="flex items-start gap-2 text-sm text-muted-foreground">
                      <Check size={14} className="text-primary mt-0.5 shrink-0" />
                      {f}
                    </li>
                  ))}
                </ul>
                <Link to={plan.name === 'Enterprise' ? '#' : '/payment'}>
                  <Button
                    className="w-full gap-1"
                    variant={plan.highlight ? 'default' : 'outline'}
                  >
                    {plan.name === 'Enterprise' ? 'Contact Sales' : 'Get Started'}
                    <ArrowRight size={14} />
                  </Button>
                </Link>
              </motion.div>
            ))}
          </div>
        )}

        {/* Top Up */}
        {activeTab === 'topup' && (
          <div className="max-w-3xl mx-auto">
            <motion.div className="text-center mb-8" initial="hidden" animate="visible" variants={fadeUp} custom={0}>
              <h2 className="text-2xl font-bold mb-2">Top Up Credits</h2>
              <p className="text-muted-foreground">Need more credits? Buy additional packs anytime.</p>
            </motion.div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {topUpOptions.map((opt, i) => (
                <motion.div
                  key={opt.credits}
                  className="rounded-xl border border-border bg-card p-5 flex items-center justify-between hover:border-primary/30 transition-colors"
                  initial="hidden" animate="visible" variants={fadeUp} custom={i + 1}
                >
                  <div>
                    <p className="font-bold text-lg">{opt.credits} Credits</p>
                    <p className="text-xs text-muted-foreground">{opt.perCredit}/credit</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-bold text-xl">{opt.price}</span>
                    <Link to="/payment">
                      <Button size="sm" className="gap-1">Buy <ArrowUpRight size={12} /></Button>
                    </Link>
                  </div>
                </motion.div>
              ))}
            </div>
            <motion.div
              className="mt-6 rounded-xl border border-border bg-card p-5"
              initial="hidden" animate="visible" variants={fadeUp} custom={5}
            >
              <h3 className="font-semibold mb-3 flex items-center gap-2"><CreditCard size={16} /> Custom Amount</h3>
              <div className="flex gap-3">
                <Input type="number" placeholder="Enter credit amount" className="max-w-xs" />
                <Link to="/payment"><Button className="gap-1">Purchase <ArrowRight size={14} /></Button></Link>
              </div>
              <p className="text-xs text-muted-foreground mt-2">Minimum 10 credits. Volume discounts apply for 5000+ credits.</p>
            </motion.div>
          </div>
        )}

        {/* Gift & Redeem */}
        {activeTab === 'gift' && (
          <div className="max-w-2xl mx-auto space-y-8">
            {/* Purchase Gift Card */}
            <motion.div
              className="rounded-xl border border-border bg-card p-6"
              initial="hidden" animate="visible" variants={fadeUp} custom={1}
            >
              <h3 className="font-bold text-lg mb-1 flex items-center gap-2"><Gift size={18} /> Purchase Gift Card</h3>
              <p className="text-sm text-muted-foreground mb-5">Send Doculix credits to a colleague or friend.</p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
                {[50, 100, 250, 500].map((amt) => (
                  <button
                    key={amt}
                    className="rounded-lg border border-border bg-muted/50 hover:border-primary/50 p-3 text-center transition-colors"
                  >
                    <p className="font-bold">{amt}</p>
                    <p className="text-xs text-muted-foreground">credits</p>
                  </button>
                ))}
              </div>
              <div className="flex gap-3">
                <Input placeholder="Recipient email" className="flex-1" />
                <Link to="/payment"><Button className="gap-1">Send Gift <Gift size={14} /></Button></Link>
              </div>
            </motion.div>

            {/* Redeem Code */}
            <motion.div
              className="rounded-xl border border-border bg-card p-6"
              initial="hidden" animate="visible" variants={fadeUp} custom={2}
            >
              <h3 className="font-bold text-lg mb-1 flex items-center gap-2"><Sparkles size={18} /> Redeem Code</h3>
              <p className="text-sm text-muted-foreground mb-5">Have a gift card or promo code? Redeem it here.</p>
              <div className="flex gap-3">
                <Input
                  placeholder="Enter gift card or promo code"
                  value={giftCode}
                  onChange={(e) => setGiftCode(e.target.value)}
                  className="flex-1 font-mono"
                />
                <Button className="gap-1" disabled={!giftCode.trim()}>Redeem <ArrowRight size={14} /></Button>
              </div>
            </motion.div>
          </div>
        )}

        {/* FAQ */}
        <div className="mt-24 max-w-3xl mx-auto">
          <h2 className="text-2xl font-bold text-center mb-8">Frequently asked questions</h2>
          <div className="space-y-4">
            {[
              { q: 'What is a credit?', a: '1 credit = 1 page processed. Whether it\'s a single-page receipt or a page in a multi-page PDF, each page costs 1 credit.' },
              { q: 'Do credits expire?', a: 'Credits purchased with plans roll over for up to 12 months. Top-up credits never expire.' },
              { q: 'Can I upgrade or downgrade anytime?', a: 'Yes. You can change your plan at any time. Remaining credits will carry over to your new plan.' },
              { q: 'What payment methods do you accept?', a: 'We accept all major credit cards, PayPal, and wire transfers for enterprise plans.' },
              { q: 'How do gift cards work?', a: 'Purchase a gift card with any credit amount. The recipient receives an email with a redemption code they can apply to their account.' },
            ].map((item) => (
              <div key={item.q} className="rounded-lg border border-border bg-card p-5">
                <h3 className="font-semibold text-sm mb-1">{item.q}</h3>
                <p className="text-sm text-muted-foreground">{item.a}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-border py-8 mt-12">
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg gradient-primary flex items-center justify-center">
              <FileText size={12} className="text-primary-foreground" />
            </div>
            <span className="font-bold text-sm font-display">Doculix</span>
          </div>
          <p className="text-xs text-muted-foreground">© 2026 Doculix. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default PricingPage;
