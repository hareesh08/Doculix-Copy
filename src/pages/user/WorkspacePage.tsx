import { FolderOpen, FileText, Download, Trash2, HardDrive } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';

const mockFiles = [
  { id: '1', name: 'Invoice_Batch_Q4.zip', size: '45.2 MB', date: '2024-12-10', type: 'result' },
  { id: '2', name: 'Receipts_Dec.zip', size: '12.8 MB', date: '2024-12-15', type: 'result' },
  { id: '3', name: 'contracts_scan.pdf', size: '8.9 MB', date: '2024-12-16', type: 'upload' },
  { id: '4', name: 'tax_docs_2024.pdf', size: '3.2 MB', date: '2024-12-14', type: 'upload' },
];

const WorkspacePage = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Workspace</h1>

      {/* Storage */}
      <div className="rounded-lg border border-border bg-card p-4">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2 text-sm font-medium">
            <HardDrive size={16} className="text-muted-foreground" />
            Storage Usage
          </div>
          <span className="text-xs text-muted-foreground">2.4 GB / 10 GB</span>
        </div>
        <Progress value={24} className="h-2" />
      </div>

      {/* Files */}
      <div className="rounded-lg border border-border bg-card overflow-hidden">
        <div className="p-4 border-b border-border">
          <h2 className="text-sm font-semibold flex items-center gap-2">
            <FolderOpen size={16} /> Files
          </h2>
        </div>
        <div className="divide-y divide-border">
          {mockFiles.map((file) => (
            <div key={file.id} className="flex items-center justify-between p-4 hover:bg-muted/30 transition-colors">
              <div className="flex items-center gap-3 min-w-0">
                <FileText size={16} className="text-muted-foreground flex-shrink-0" />
                <div className="min-w-0">
                  <p className="text-sm font-medium truncate">{file.name}</p>
                  <p className="text-xs text-muted-foreground">{file.size} • {file.date}</p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                <Button variant="ghost" size="sm" className="h-8 w-8 p-0"><Download size={14} /></Button>
                <Button variant="ghost" size="sm" className="h-8 w-8 p-0 text-destructive"><Trash2 size={14} /></Button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default WorkspacePage;
