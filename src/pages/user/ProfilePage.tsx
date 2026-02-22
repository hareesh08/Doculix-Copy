import { User, Lock, Mail } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useAuthStore } from '@/store';

const ProfilePage = () => {
  const user = useAuthStore((s) => s.user);

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Profile</h1>

      <div className="rounded-lg border border-border bg-card p-6 space-y-4">
        <div className="flex items-center gap-4 mb-4">
          <div className="w-16 h-16 rounded-full gradient-primary flex items-center justify-center text-xl font-bold text-primary-foreground">
            {user?.name?.charAt(0)}
          </div>
          <div>
            <h2 className="font-semibold">{user?.name}</h2>
            <p className="text-sm text-muted-foreground">{user?.email}</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <Label>Full Name</Label>
            <Input defaultValue={user?.name} />
          </div>
          <div className="space-y-1.5">
            <Label>Email</Label>
            <Input defaultValue={user?.email} type="email" />
          </div>
        </div>
        <Button className="gap-2"><User size={14} /> Update Profile</Button>
      </div>

      <div className="rounded-lg border border-border bg-card p-6 space-y-4">
        <h3 className="font-semibold flex items-center gap-2"><Lock size={16} /> Change Password</h3>
        <div className="space-y-3 max-w-sm">
          <div className="space-y-1.5">
            <Label>Current Password</Label>
            <Input type="password" placeholder="••••••••" />
          </div>
          <div className="space-y-1.5">
            <Label>New Password</Label>
            <Input type="password" placeholder="••••••••" />
          </div>
          <div className="space-y-1.5">
            <Label>Confirm New Password</Label>
            <Input type="password" placeholder="••••••••" />
          </div>
        </div>
        <Button variant="secondary" className="gap-2"><Lock size={14} /> Update Password</Button>
      </div>

      <div className="rounded-lg border border-border bg-card p-6 space-y-4">
        <h3 className="font-semibold flex items-center gap-2"><Mail size={16} /> Email Preferences</h3>
        <p className="text-sm text-muted-foreground">Manage your email notification settings.</p>
        <Button variant="secondary">Manage Preferences</Button>
      </div>
    </div>
  );
};

export default ProfilePage;
