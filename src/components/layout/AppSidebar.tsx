import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store';
import {
  LayoutDashboard, FolderOpen, FileText, Plus, CreditCard, User,
  Users, Activity, Server, DollarSign, Key, Mail, Settings,
  ChevronLeft, LogOut, Shield, Gift, Tag, ScanLine
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface NavItem {
  label: string;
  path: string;
  icon: React.ReactNode;
}

const userNav: NavItem[] = [
  { label: 'Dashboard', path: '/dashboard', icon: <LayoutDashboard size={18} /> },
  { label: 'Workspace', path: '/dashboard/workspace', icon: <FolderOpen size={18} /> },
  { label: 'Jobs', path: '/dashboard/jobs', icon: <FileText size={18} /> },
  { label: 'New Job', path: '/dashboard/jobs/new', icon: <Plus size={18} /> },
  { label: 'Credits', path: '/dashboard/credits', icon: <CreditCard size={18} /> },
  { label: 'Profile', path: '/dashboard/profile', icon: <User size={18} /> },
];

const adminNav: NavItem[] = [
  { label: 'Admin Dashboard', path: '/admin/dashboard', icon: <Shield size={18} /> },
  { label: 'Users', path: '/admin/users', icon: <Users size={18} /> },
  { label: 'Queue', path: '/admin/queue', icon: <Activity size={18} /> },
  { label: 'Resources', path: '/admin/resources', icon: <Server size={18} /> },
  { label: 'Billing', path: '/admin/billing', icon: <DollarSign size={18} /> },
  { label: 'API Keys', path: '/admin/api-keys', icon: <Key size={18} /> },
  { label: 'SMTP', path: '/admin/smtp', icon: <Mail size={18} /> },
  { label: 'Config', path: '/admin/config', icon: <Settings size={18} /> },
  { label: 'Offers', path: '/admin/offers', icon: <Gift size={18} /> },
  { label: 'OCR Settings', path: '/admin/ocr-settings', icon: <ScanLine size={18} /> },
  { label: 'Pricing', path: '/admin/pricing', icon: <Tag size={18} /> },
];

export const AppSidebar = () => {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside
      className={cn(
        "flex flex-col h-screen bg-sidebar border-r border-sidebar-border transition-all duration-300 sticky top-0",
        collapsed ? "w-16" : "w-60"
      )}
    >
      {/* Logo */}
      <div className="flex items-center gap-2 px-4 h-14 border-b border-sidebar-border">
        <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center flex-shrink-0 shadow-sm">
          <FileText size={16} className="text-primary-foreground" />
        </div>
        {!collapsed && (
          <span className="text-sidebar-accent-foreground font-semibold text-sm tracking-tight font-display">
            Doculix
          </span>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-1">
        {!collapsed && (
          <p className="text-[10px] uppercase tracking-widest text-sidebar-muted px-2 mb-2 font-medium">
            Workspace
          </p>
        )}
        {userNav.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={cn(
              "flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm transition-colors",
              location.pathname === item.path
                ? "bg-sidebar-accent text-sidebar-primary"
                : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
            )}
          >
            {item.icon}
            {!collapsed && <span>{item.label}</span>}
          </Link>
        ))}

        {user?.role === 'admin' && (
          <>
            {!collapsed && (
              <p className="text-[10px] uppercase tracking-widest text-sidebar-muted px-2 mt-5 mb-2 font-medium">
                Admin
              </p>
            )}
            {adminNav.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  "flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm transition-colors",
                  location.pathname === item.path
                    ? "bg-sidebar-accent text-sidebar-primary"
                    : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                )}
              >
                {item.icon}
                {!collapsed && <span>{item.label}</span>}
              </Link>
            ))}
          </>
        )}
      </nav>

      {/* Footer */}
      <div className="border-t border-sidebar-border p-2 space-y-1">
        <button
          onClick={handleLogout}
          className="flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm text-sidebar-foreground hover:bg-sidebar-accent hover:text-destructive transition-colors w-full"
        >
          <LogOut size={18} />
          {!collapsed && <span>Log out</span>}
        </button>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm text-sidebar-foreground hover:bg-sidebar-accent transition-colors w-full"
        >
          <ChevronLeft size={18} className={cn("transition-transform", collapsed && "rotate-180")} />
          {!collapsed && <span>Collapse</span>}
        </button>
      </div>
    </aside>
  );
};
