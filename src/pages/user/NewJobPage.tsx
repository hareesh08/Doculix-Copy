import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { ChevronRight, ChevronLeft, Rocket } from 'lucide-react';
import StepIndicator from '@/components/job-wizard/StepIndicator';
import StepJobDetails from '@/components/job-wizard/StepJobDetails';
import StepUpload from '@/components/job-wizard/StepUpload';
import StepKeywords from '@/components/job-wizard/StepKeywords';
import StepReview from '@/components/job-wizard/StepReview';
import OfferToast from '@/components/job-wizard/OfferToast';

const steps = ['Details', 'Upload', 'Keywords', 'Review'];

const NewJobPage = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [jobName, setJobName] = useState('');
  const [files, setFiles] = useState<File[]>([]);
  const [selectedKeywords, setSelectedKeywords] = useState<string[]>([]);

  const totalPages = files.length;
  const canProceed = [
    jobName.trim().length > 0,
    files.length > 0,
    selectedKeywords.length > 0,
    true,
  ];

  const handleSubmit = () => {
    navigate('/dashboard/jobs');
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6 px-2 sm:px-0">
      <h1 className="text-xl sm:text-2xl font-bold tracking-tight">Create New Job</h1>

      <StepIndicator steps={steps} currentStep={step} onStepClick={setStep} />

      {/* Step content */}
      <div className="rounded-xl border border-border bg-card p-4 sm:p-6 min-h-[280px]">
        {step === 0 && <StepJobDetails jobName={jobName} setJobName={setJobName} />}
        {step === 1 && <StepUpload files={files} setFiles={setFiles} />}
        {step === 2 && (
          <StepKeywords
            selectedKeywords={selectedKeywords}
            setSelectedKeywords={setSelectedKeywords}
          />
        )}
        {step === 3 && (
          <StepReview
            jobName={jobName}
            fileCount={files.length}
            totalPages={totalPages}
            selectedKeywords={selectedKeywords}
          />
        )}
      </div>

      {/* Navigation */}
      <div className="flex justify-between">
        <Button
          variant="secondary"
          onClick={() => setStep(step - 1)}
          disabled={step === 0}
          className="gap-1"
        >
          <ChevronLeft size={16} /> Back
        </Button>
        {step < steps.length - 1 ? (
          <Button
            onClick={() => setStep(step + 1)}
            disabled={!canProceed[step]}
            className="gap-1"
          >
            Next <ChevronRight size={16} />
          </Button>
        ) : (
          <Button onClick={handleSubmit} className="gap-1.5">
            <Rocket size={16} /> Start Processing
          </Button>
        )}
      </div>

      {/* Promotional offer popup */}
      <OfferToast />
    </div>
  );
};

export default NewJobPage;
