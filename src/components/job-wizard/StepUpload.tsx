import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, Image, FileIcon, FileText } from 'lucide-react';
import { cn } from '@/lib/utils';

interface StepUploadProps {
  files: File[];
  setFiles: (files: File[]) => void;
}

const StepUpload = ({ files, setFiles }: StepUploadProps) => {
  const onDrop = useCallback(
    (accepted: File[]) => {
      setFiles([...files, ...accepted].slice(0, 250));
    },
    [files, setFiles]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/jpeg': [], 'image/png': [], 'application/pdf': [] },
    maxFiles: 250,
  });

  const removeFile = (index: number) => {
    setFiles(files.filter((_, j) => j !== index));
  };

  const getFileIcon = (file: File) => {
    if (file.type === 'application/pdf') return <FileText size={14} className="text-destructive/70" />;
    if (file.type.startsWith('image/')) return <Image size={14} className="text-info" />;
    return <FileIcon size={14} className="text-warning" />;
  };

  const totalSize = files.reduce((acc, f) => acc + f.size, 0);

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={cn(
          "relative border-2 border-dashed rounded-xl p-6 sm:p-10 text-center cursor-pointer transition-all duration-200",
          isDragActive
            ? "border-primary bg-primary/5 scale-[1.01]"
            : "border-border hover:border-muted-foreground/50 hover:bg-muted/30"
        )}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center gap-3">
          <div className={cn(
            "w-12 h-12 rounded-full flex items-center justify-center transition-colors",
            isDragActive ? "bg-primary/10" : "bg-muted"
          )}>
            <Upload size={20} className={cn(isDragActive ? "text-primary" : "text-muted-foreground")} />
          </div>
          <div>
            <p className="text-sm font-medium">
              {isDragActive ? "Drop files here..." : "Drop files or click to browse"}
            </p>
            <p className="text-xs text-muted-foreground mt-1">
              JPG, PNG, PDF • Up to 250 files
            </p>
          </div>
        </div>
      </div>

      {/* File stats */}
      {files.length > 0 && (
        <div className="flex items-center gap-4 text-xs text-muted-foreground">
          <span className="font-mono font-medium text-foreground">{files.length}</span> file(s)
          <span>•</span>
          <span className="font-mono">{(totalSize / 1024 / 1024).toFixed(1)} MB</span>
          <button
            onClick={() => setFiles([])}
            className="ml-auto text-destructive/70 hover:text-destructive text-xs underline-offset-2 hover:underline"
          >
            Clear all
          </button>
        </div>
      )}

      {/* File list */}
      {files.length > 0 && (
        <div className="space-y-1 max-h-52 overflow-y-auto rounded-lg border border-border">
          {files.map((file, i) => (
            <div
              key={i}
              className="flex items-center justify-between px-3 py-2 text-sm hover:bg-muted/50 transition-colors group"
            >
              <div className="flex items-center gap-2.5 min-w-0 flex-1">
                {getFileIcon(file)}
                <span className="truncate text-foreground/90">{file.name}</span>
                <span className="text-xs text-muted-foreground font-mono flex-shrink-0">
                  {(file.size / 1024).toFixed(0)} KB
                </span>
              </div>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  removeFile(i);
                }}
                className="text-muted-foreground/50 hover:text-destructive ml-2 flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity"
              >
                <X size={14} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default StepUpload;
