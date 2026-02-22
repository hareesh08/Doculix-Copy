import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Zap, Shield, Globe, FileText, BarChart3, Lock,
  ArrowRight, Check, Star, ChevronRight
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { HeroSection } from '@/components/landing/HeroSection';
import { Navbar } from '@/components/landing/Navbar';
import { Footer } from '@/components/landing/Footer';

const fadeUp = {
  hidden: { opacity: 0, y: 30 },
  visible: (i: number) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.1, duration: 0.5, ease: [0, 0, 0.2, 1] as const }
  })
};

const features = [
  { icon: <Zap size={22} />, title: 'Lightning Fast OCR', desc: 'Process thousands of pages in minutes with GPU-accelerated extraction engine.', color: 'from-primary/20 to-primary/5' },
  { icon: <Shield size={22} />, title: 'Enterprise Security', desc: 'SOC2 compliant with end-to-end encryption. Your data never leaves our secure infrastructure.', color: 'from-success/20 to-success/5' },
  { icon: <Globe size={22} />, title: 'Multi-Language Support', desc: 'Extract text from 50+ languages with automatic language detection.', color: 'from-info/20 to-info/5' },
  { icon: <FileText size={22} />, title: 'Smart Keywords', desc: 'Define custom extraction keywords and get structured JSON/CSV output instantly.', color: 'from-warning/20 to-warning/5' },
  { icon: <BarChart3 size={22} />, title: 'Analytics Dashboard', desc: 'Real-time processing stats, usage tracking, and detailed job history.', color: 'from-primary/20 to-primary/5' },
  { icon: <Lock size={22} />, title: 'API Access', desc: 'RESTful API with webhooks, SDKs for Python, Node.js, and more.', color: 'from-destructive/20 to-destructive/5' },
];

const LandingPage = () => (
  <div className="min-h-screen bg-background">
    <Navbar />
    <HeroSection />

    {/* Features */}
    <section id="features" className="py-28 relative">
      <div className="absolute inset-0 gradient-mesh opacity-50" />
      <div className="max-w-7xl mx-auto px-6 relative">
        <div className="text-center mb-16">
          <motion.span
            className="inline-block text-xs font-semibold tracking-widest uppercase text-primary mb-3"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={0}
          >
            Features
          </motion.span>
          <motion.h2
            className="text-3xl md:text-4xl font-bold font-display tracking-tight mb-4"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={1}
          >
            Everything you need for <br className="hidden sm:block" />
            <span className="gradient-text">document processing</span>
          </motion.h2>
          <motion.p
            className="text-muted-foreground max-w-xl mx-auto"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={2}
          >
            From single-page receipts to million-page archives, Doculix handles it all.
          </motion.p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              className="group p-6 rounded-2xl border border-border bg-card/80 backdrop-blur-sm hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5 transition-all duration-300"
              initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={i}
            >
              <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${f.color} flex items-center justify-center mb-4 text-foreground group-hover:scale-110 transition-transform`}>
                {f.icon}
              </div>
              <h3 className="font-semibold text-lg mb-2 font-display">{f.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{f.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>

    {/* How It Works */}
    <section className="py-28 bg-muted/30">
      <div className="max-w-7xl mx-auto px-6">
        <div className="text-center mb-16">
          <motion.span
            className="inline-block text-xs font-semibold tracking-widest uppercase text-primary mb-3"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={0}
          >
            How It Works
          </motion.span>
          <motion.h2
            className="text-3xl md:text-4xl font-bold font-display tracking-tight mb-4"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={1}
          >
            Three steps to structured data
          </motion.h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-4xl mx-auto">
          {[
            { step: '01', title: 'Upload Documents', desc: 'Drag & drop PDFs, images, or scanned documents. Batch upload supported.' },
            { step: '02', title: 'Define Keywords', desc: 'Set extraction keywords like invoice_no, date, total — or use our smart templates.' },
            { step: '03', title: 'Get Structured Data', desc: 'Download results as JSON, CSV, or Excel. Integrate via API or webhooks.' },
          ].map((item, i) => (
            <motion.div key={item.step} className="text-center relative" initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={i}>
              <div className="w-16 h-16 rounded-2xl gradient-primary text-primary-foreground flex items-center justify-center font-mono font-bold text-xl mx-auto mb-5 shadow-lg shadow-primary/20">
                {item.step}
              </div>
              {i < 2 && (
                <ChevronRight size={20} className="hidden md:block absolute top-8 -right-6 text-muted-foreground/40" />
              )}
              <h3 className="font-semibold text-lg mb-2 font-display">{item.title}</h3>
              <p className="text-sm text-muted-foreground">{item.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>

    {/* Testimonials */}
    <section id="testimonials" className="py-28">
      <div className="max-w-7xl mx-auto px-6">
        <div className="text-center mb-16">
          <motion.span
            className="inline-block text-xs font-semibold tracking-widest uppercase text-primary mb-3"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={0}
          >
            Testimonials
          </motion.span>
          <motion.h2
            className="text-3xl md:text-4xl font-bold font-display tracking-tight"
            initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={1}
          >
            Trusted by teams worldwide
          </motion.h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto">
          {[
            { name: 'Sarah Chen', role: 'CTO, FinanceHub', quote: 'Doculix cut our invoice processing time by 90%. The accuracy is remarkable.' },
            { name: 'James Wright', role: 'Ops Manager, LogiTrack', quote: 'We process 50k shipping labels monthly. Doculix handles it effortlessly.' },
            { name: 'Maria Garcia', role: 'Director, LegalDocs Inc', quote: 'The keyword extraction feature is a game-changer for contract analysis.' },
          ].map((t, i) => (
            <motion.div key={t.name} className="p-6 rounded-2xl border border-border bg-card" initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={i}>
              <div className="flex gap-1 mb-4">
                {[...Array(5)].map((_, j) => <Star key={j} size={14} className="fill-warning text-warning" />)}
              </div>
              <p className="text-sm text-muted-foreground mb-5 leading-relaxed italic">"{t.quote}"</p>
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-full gradient-primary flex items-center justify-center text-xs font-bold text-primary-foreground">
                  {t.name.charAt(0)}
                </div>
                <div>
                  <p className="font-semibold text-sm">{t.name}</p>
                  <p className="text-xs text-muted-foreground">{t.role}</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>

    {/* CTA */}
    <section className="py-28 relative overflow-hidden">
      <div className="absolute inset-0 gradient-mesh" />
      <div className="max-w-3xl mx-auto px-6 text-center relative">
        <motion.h2
          className="text-3xl md:text-4xl font-bold font-display tracking-tight mb-4"
          initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={0}
        >
          Ready to automate your <span className="gradient-text">document processing</span>?
        </motion.h2>
        <motion.p
          className="text-muted-foreground mb-8"
          initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={1}
        >
          Start with a $2 trial — 100 credits included. No commitment.
        </motion.p>
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true }} variants={fadeUp} custom={2}>
          <Link to="/register">
            <Button size="lg" className="gap-2 text-base px-10 shadow-lg shadow-primary/20">
              Start Free Trial <ArrowRight size={16} />
            </Button>
          </Link>
        </motion.div>
      </div>
    </section>

    <Footer />
  </div>
);

export default LandingPage;