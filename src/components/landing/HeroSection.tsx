import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i: number) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.12, duration: 0.6, ease: [0, 0, 0.2, 1] as const }
  })
};

const stats = [
  { value: '10M+', label: 'Pages Processed' },
  { value: '99.7%', label: 'Accuracy Rate' },
  { value: '50+', label: 'Languages' },
  { value: '<2s', label: 'Avg Processing' },
];

export const HeroSection = () => (
  <section className="relative overflow-hidden">
    {/* Decorative blobs */}
    <div className="absolute inset-0 gradient-mesh" />
    <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary/8 rounded-full blur-3xl animate-float" />
    <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-primary/5 rounded-full blur-3xl animate-float" style={{ animationDelay: '3s' }} />

    <div className="max-w-7xl mx-auto px-6 pt-28 pb-24 text-center relative">
      <motion.div initial="hidden" animate="visible" variants={fadeUp} custom={0}>
        <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary/10 text-primary text-xs font-semibold mb-8 border border-primary/20">
          <Sparkles size={12} /> 1 Credit = 1 Page — Simple, Transparent Pricing
        </span>
      </motion.div>

      <motion.h1
        className="text-4xl sm:text-5xl lg:text-7xl font-extrabold tracking-tight leading-[1.1] mb-6 font-display"
        initial="hidden" animate="visible" variants={fadeUp} custom={1}
      >
        Extract Data from <br />
        Documents{' '}
        <span className="gradient-text">at Scale</span>
      </motion.h1>

      <motion.p
        className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-10 leading-relaxed"
        initial="hidden" animate="visible" variants={fadeUp} custom={2}
      >
        Doculix turns invoices, receipts, contracts, and any document into structured, actionable data. Powered by AI with 99.7% accuracy.
      </motion.p>

      <motion.div className="flex flex-col sm:flex-row items-center justify-center gap-4" initial="hidden" animate="visible" variants={fadeUp} custom={3}>
        <Link to="/register">
          <Button size="lg" className="gap-2 text-base px-8 shadow-lg shadow-primary/25 h-12">
            Start Free Trial <ArrowRight size={16} />
          </Button>
        </Link>
        <Link to="/pricing">
          <Button size="lg" variant="outline" className="text-base px-8 h-12">
            View Pricing
          </Button>
        </Link>
      </motion.div>

      {/* Stats */}
      <motion.div
        className="grid grid-cols-2 sm:grid-cols-4 gap-8 mt-24 max-w-3xl mx-auto"
        initial="hidden" animate="visible" variants={fadeUp} custom={4}
      >
        {stats.map((s) => (
          <div key={s.label} className="text-center">
            <p className="text-3xl md:text-4xl font-bold gradient-text font-display">{s.value}</p>
            <p className="text-sm text-muted-foreground mt-1">{s.label}</p>
          </div>
        ))}
      </motion.div>
    </div>
  </section>
);