import { Outlet } from 'react-router-dom';
import { AppSidebar } from './AppSidebar';
import { useAuthStore } from '@/store';
import { CreditCard } from 'lucide-react';

export const DashboardLayout = () => {
  const user = useAuthStore((s) => s.user);

  return (
    <div className="flex min-h-screen bg-background">
      <AppSidebar />
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top bar */}
        <header className="h-14 border-b border-border flex items-center justify-between px-6 bg-card/50 backdrop-blur-sm sticky top-0 z-10">
          <div />
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1.5 text-sm font-medium bg-primary/10 text-primary px-3 py-1 rounded-full">
              <CreditCard size={14} />
              <span className="font-mono">{user?.credits?.toLocaleString()}</span>
              <span className="text-muted-foreground text-xs">credits</span>
            </div>
            <div className="w-8 h-8 rounded-full gradient-primary flex items-center justify-center text-xs font-semibold text-primary-foreground">
              {user?.name?.charAt(0) || 'U'}
            </div>
          </div>
        </header>

        {/* Main content */}
        <main className="flex-1 p-6 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
