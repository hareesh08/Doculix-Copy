import { Users, Search, MoreHorizontal, CreditCard, Ban, CheckCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

const mockUsers = [
  { id: '1', name: 'John Doe', email: 'john@example.com', credits: 1200, jobs: 34, active: true, joined: '2024-06-15' },
  { id: '2', name: 'Sarah Wilson', email: 'sarah@example.com', credits: 450, jobs: 12, active: true, joined: '2024-08-22' },
  { id: '3', name: 'Mike Chen', email: 'mike@example.com', credits: 3800, jobs: 89, active: true, joined: '2024-03-10' },
  { id: '4', name: 'Emily Brown', email: 'emily@example.com', credits: 0, jobs: 5, active: false, joined: '2024-11-01' },
  { id: '5', name: 'Alex Turner', email: 'alex@example.com', credits: 720, jobs: 27, active: true, joined: '2024-09-18' },
];

const UsersPage = () => (
  <div className="max-w-6xl mx-auto space-y-4">
    <div className="flex items-center justify-between">
      <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2"><Users size={24} /> Users</h1>
      <Button className="gap-2">Add User</Button>
    </div>

    <div className="relative max-w-xs">
      <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
      <Input placeholder="Search users…" className="pl-8 h-9" />
    </div>

    <div className="rounded-lg border border-border bg-card overflow-hidden">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border bg-muted/50">
            <th className="text-left p-3 font-medium text-muted-foreground">User</th>
            <th className="text-left p-3 font-medium text-muted-foreground hidden md:table-cell">Credits</th>
            <th className="text-left p-3 font-medium text-muted-foreground hidden md:table-cell">Jobs</th>
            <th className="text-left p-3 font-medium text-muted-foreground">Status</th>
            <th className="text-left p-3 font-medium text-muted-foreground hidden lg:table-cell">Joined</th>
            <th className="text-right p-3 font-medium text-muted-foreground">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {mockUsers.map((u) => (
            <tr key={u.id} className="hover:bg-muted/30 transition-colors">
              <td className="p-3">
                <div>
                  <p className="font-medium">{u.name}</p>
                  <p className="text-xs text-muted-foreground">{u.email}</p>
                </div>
              </td>
              <td className="p-3 hidden md:table-cell">
                <span className="font-mono text-sm">{u.credits.toLocaleString()}</span>
              </td>
              <td className="p-3 hidden md:table-cell font-mono text-muted-foreground">{u.jobs}</td>
              <td className="p-3">
                {u.active ? (
                  <span className="inline-flex items-center gap-1 text-xs text-success"><CheckCircle size={12} /> Active</span>
                ) : (
                  <span className="inline-flex items-center gap-1 text-xs text-destructive"><Ban size={12} /> Disabled</span>
                )}
              </td>
              <td className="p-3 hidden lg:table-cell text-xs text-muted-foreground">{u.joined}</td>
              <td className="p-3 text-right">
                <div className="flex justify-end gap-1">
                  <Button variant="ghost" size="sm" className="h-7 px-2 text-xs gap-1"><CreditCard size={12} /> Adjust</Button>
                  <Button variant="ghost" size="sm" className="h-7 w-7 p-0"><MoreHorizontal size={14} /></Button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </div>
);

export default UsersPage;
