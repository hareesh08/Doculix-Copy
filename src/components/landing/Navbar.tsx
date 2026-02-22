import { Link } from 'react-router-dom';
import { FileText, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';

export const Navbar = () => (
  <header className="sticky top-0 z-50 border-b border-border/60 bg-background/70 backdrop-blur-xl">
    <div className="max-w-7xl mx-auto flex items-center justify-between px-6 h-16">
      <Link to="/" className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm">
          <FileText size={16} className="text-primary-foreground" />
        </div>
        <span className="font-bold text-lg tracking-tight font-display">Doculix</span>
      </Link>
      <nav className="hidden md:flex items-center gap-8 text-sm text-muted-foreground">
        <a href="#features" className="hover:text-foreground transition-colors">Features</a>
        <Link to="/pricing" className="hover:text-foreground transition-colors">Pricing</Link>
        <a href="#testimonials" className="hover:text-foreground transition-colors">Testimonials</a>
      </nav>
      <div className="flex items-center gap-3">
        <Link to="/login"><Button variant="ghost" size="sm">Sign In</Button></Link>
        <Link to="/register"><Button size="sm" className="gap-1 shadow-sm shadow-primary/20">Get Started <ArrowRight size={14} /></Button></Link>
      </div>
    </div>
  </header>
);