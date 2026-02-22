import { Link } from 'react-router-dom';
import { FileText, ArrowLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';

const PrivacyPage = () => {
  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-50 border-b border-border/60 bg-background/70 backdrop-blur-xl">
        <div className="max-w-4xl mx-auto flex items-center justify-between px-6 h-16">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm">
              <FileText size={16} className="text-primary-foreground" />
            </div>
            <span className="font-bold text-lg tracking-tight font-display">Doculix</span>
          </Link>
          <Link to="/register"><Button variant="ghost" size="sm" className="gap-1"><ArrowLeft size={14} /> Back</Button></Link>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-6 py-12">
        <h1 className="text-3xl font-extrabold tracking-tight mb-2 font-display">Privacy & Data Policy</h1>
        <p className="text-sm text-muted-foreground mb-8">Last updated: February 22, 2026</p>

        <div className="prose prose-sm max-w-none space-y-8 text-muted-foreground">
          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">1. Introduction</h2>
            <p>This Privacy & Data Policy ("Policy") describes how Doculix ("Company", "we", "us") collects, uses, stores, and handles your information when you use our Service. By using Doculix, you consent to the practices described in this Policy.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">2. Information We Collect</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li><strong>Account Information:</strong> Name, email address, and password (encrypted).</li>
              <li><strong>Payment Information:</strong> Processed by third-party payment providers. We do not store credit card numbers.</li>
              <li><strong>Uploaded Documents:</strong> Files you upload for OCR processing.</li>
              <li><strong>Usage Data:</strong> Job history, credit usage, login timestamps, IP addresses, browser type.</li>
              <li><strong>Cookies:</strong> Session cookies for authentication and analytics cookies for service improvement.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">3. How We Use Your Data</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li>To provide and maintain the OCR processing service.</li>
              <li>To process payments and manage your account.</li>
              <li>To transmit your documents to third-party OCR/LLM API providers for processing.</li>
              <li>To send service-related notifications and updates.</li>
              <li>To improve our Service through aggregated, anonymized analytics.</li>
              <li>To comply with legal obligations.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">4. Third-Party Data Sharing</h2>
            <p>We share your data with third parties only as follows:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li><strong>OCR/LLM API Providers:</strong> Your uploaded documents are transmitted to third-party API providers for processing. We have no control over how these providers handle, store, or retain your data.</li>
              <li><strong>Payment Processors:</strong> Payment details are handled by third-party processors (e.g., Stripe).</li>
              <li><strong>Cloud Infrastructure:</strong> Your data is stored on third-party cloud hosting providers.</li>
              <li>We do <strong>not sell</strong> your personal information to advertisers or data brokers.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">5. Data Security Disclaimer</h2>
            <p>While we implement commercially reasonable security measures including encryption in transit (TLS/SSL) and at rest, <strong>we cannot guarantee</strong> the absolute security of your data. You acknowledge that:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>No method of electronic storage or transmission is 100% secure.</li>
              <li>We are <strong>not responsible</strong> for any unauthorized access, data breaches, hacking, or security incidents affecting your data.</li>
              <li>We are <strong>not liable</strong> for data breaches occurring at third-party API providers, cloud hosting providers, or payment processors.</li>
              <li>You upload and process documents <strong>at your own risk</strong>.</li>
              <li>We strongly advise against uploading highly sensitive, classified, or regulated documents (e.g., medical records, financial statements, government documents) unless you fully accept the associated risks.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">6. Cloud Storage Policy</h2>
            <p>Doculix provides temporary cloud storage with the following tiers:</p>
            <div className="mt-3 rounded-lg border border-border overflow-hidden">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-muted/50">
                    <th className="text-left p-3 font-semibold text-foreground">Plan</th>
                    <th className="text-left p-3 font-semibold text-foreground">Storage</th>
                    <th className="text-left p-3 font-semibold text-foreground">Price</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-t border-border">
                    <td className="p-3">Free Tier</td>
                    <td className="p-3">50 MB</td>
                    <td className="p-3">Included</td>
                  </tr>
                  <tr className="border-t border-border">
                    <td className="p-3">Standard</td>
                    <td className="p-3">500 MB</td>
                    <td className="p-3">$10/month</td>
                  </tr>
                  <tr className="border-t border-border">
                    <td className="p-3">Professional</td>
                    <td className="p-3">1 GB</td>
                    <td className="p-3">$20/month</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <ul className="list-disc pl-5 space-y-1.5 mt-3">
              <li>Storage is measured by total size of uploaded and processed files.</li>
              <li>Files exceeding the storage quota will not be accepted until space is freed.</li>
              <li>We are not responsible for data loss due to exceeding storage limits or automatic deletion.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">7. Data Retention Policy</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li><strong>Uploaded Files & Results:</strong> Automatically and permanently deleted after <strong>30 days</strong> from upload date.</li>
              <li><strong>Account Data:</strong> Retained as long as your account is active. Deleted within 14 business days of account deletion.</li>
              <li><strong>Job History & Metadata:</strong> Retained for 90 days for your reference, then permanently deleted.</li>
              <li><strong>Payment Records:</strong> Retained for 7 years as required by financial regulations.</li>
              <li><strong>Server Logs:</strong> Retained for 30 days for security and debugging, then purged.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">8. File Deletion Policy</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li><strong>Automatic Deletion:</strong> All files are permanently deleted 30 days after upload. No extensions are available.</li>
              <li><strong>Manual Deletion:</strong> You may delete files at any time through the dashboard.</li>
              <li><strong>Permanent & Irreversible:</strong> All deletions (automatic or manual) are permanent. We maintain <strong>no backups</strong> of user files after deletion.</li>
              <li><strong>Account Termination:</strong> All files are queued for permanent deletion upon account closure.</li>
              <li><strong>Violation-Based:</strong> Files violating our Terms may be deleted immediately without notice.</li>
              <li>We are <strong>not responsible</strong> for any loss resulting from file deletion, whether automatic or manual.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">9. Your Rights</h2>
            <p>Depending on your jurisdiction, you may have the right to:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>Access, correct, or delete your personal information.</li>
              <li>Export your data in a portable format.</li>
              <li>Opt out of non-essential communications.</li>
              <li>Request information about how your data is processed.</li>
            </ul>
            <p className="mt-2">To exercise these rights, contact us at <span className="text-primary">privacy@doculix.com</span>.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">10. Children's Privacy</h2>
            <p>The Service is not intended for users under the age of 18. We do not knowingly collect data from minors.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">11. Changes to This Policy</h2>
            <p>We may update this Policy periodically. We will notify users of material changes via email or in-app notification. Continued use of the Service constitutes acceptance of the updated Policy.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">12. Contact</h2>
            <p>For privacy-related inquiries: <span className="text-primary">privacy@doculix.com</span></p>
            <p>For general support: <span className="text-primary">support@doculix.com</span></p>
          </section>
        </div>
      </div>

      <footer className="border-t border-border py-8 mt-12">
        <div className="max-w-4xl mx-auto px-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg gradient-primary flex items-center justify-center">
              <FileText size={12} className="text-primary-foreground" />
            </div>
            <span className="font-bold text-sm font-display">Doculix</span>
          </div>
          <div className="flex gap-4 text-xs text-muted-foreground">
            <Link to="/privacy" className="text-primary">Privacy Policy</Link>
            <Link to="/terms" className="hover:text-primary">Terms & Conditions</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default PrivacyPage;