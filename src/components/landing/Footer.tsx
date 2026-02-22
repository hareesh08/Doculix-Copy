import { Link } from 'react-router-dom';
import { FileText } from 'lucide-react';

export const Footer = () => (
  <footer className="border-t border-border py-14 bg-muted/20">
    <div className="max-w-7xl mx-auto px-6 grid grid-cols-2 md:grid-cols-4 gap-8">
      <div>
        <div className="flex items-center gap-2 mb-4">
          <div className="w-7 h-7 rounded-lg gradient-primary flex items-center justify-center">
            <FileText size={12} className="text-primary-foreground" />
          </div>
          <span className="font-bold text-sm font-display">Doculix</span>
        </div>
        <p className="text-xs text-muted-foreground leading-relaxed">Enterprise-grade document processing powered by AI.</p>
      </div>
      <div>
        <h4 className="font-semibold text-sm mb-3">Product</h4>
        <ul className="space-y-2 text-xs text-muted-foreground">
          <li><a href="#features" className="hover:text-foreground transition-colors">Features</a></li>
          <li><Link to="/pricing" className="hover:text-foreground transition-colors">Pricing</Link></li>
          <li><a href="#" className="hover:text-foreground transition-colors">API Docs</a></li>
        </ul>
      </div>
      <div>
        <h4 className="font-semibold text-sm mb-3">Company</h4>
        <ul className="space-y-2 text-xs text-muted-foreground">
          <li><a href="#" className="hover:text-foreground transition-colors">About</a></li>
          <li><a href="#" className="hover:text-foreground transition-colors">Blog</a></li>
          <li><a href="#" className="hover:text-foreground transition-colors">Careers</a></li>
        </ul>
      </div>
      <div>
        <h4 className="font-semibold text-sm mb-3">Legal</h4>
        <ul className="space-y-2 text-xs text-muted-foreground">
          <li><Link to="/privacy" className="hover:text-foreground transition-colors">Privacy</Link></li>
          <li><Link to="/terms" className="hover:text-foreground transition-colors">Terms</Link></li>
          <li><a href="#" className="hover:text-foreground transition-colors">Security</a></li>
        </ul>
      </div>
    </div>
    <div className="max-w-7xl mx-auto px-6 mt-10 pt-8 border-t border-border">
      <p className="text-xs text-muted-foreground text-center">© 2026 Doculix. All rights reserved.</p>
    </div>
  </footer>
);