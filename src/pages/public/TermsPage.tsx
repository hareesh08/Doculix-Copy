import { Link } from 'react-router-dom';
import { FileText, ArrowLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';

const TermsPage = () => {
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
        <h1 className="text-3xl font-extrabold tracking-tight mb-2 font-display">Terms & Conditions</h1>
        <p className="text-sm text-muted-foreground mb-8">Last updated: February 22, 2026</p>

        <div className="prose prose-sm max-w-none space-y-8 text-muted-foreground">
          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">1. Acceptance of Terms</h2>
            <p>By accessing, registering for, or using Doculix ("Service"), you agree to be bound by these Terms & Conditions ("Terms"). If you do not agree to these Terms, do not use the Service. These Terms constitute a legally binding agreement between you ("User", "Customer") and Doculix ("Company", "we", "us", "our").</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">2. Service Description</h2>
            <p>Doculix is a Software-as-a-Service (SaaS) platform that provides Optical Character Recognition (OCR) processing services. We act as a <strong>third-party intermediary</strong> that utilizes third-party Large Language Model (LLM) APIs and OCR engines to process documents on behalf of our users. We do not own or operate the underlying OCR/LLM infrastructure unless explicitly stated otherwise.</p>
            <p>In the future, we may transition to self-hosted OCR processing infrastructure and/or proprietary APIs. The OCR API engine and provider are configurable by the platform administrator and may change at any time without prior notice to users.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">3. Third-Party API Disclaimer</h2>
            <p>Our Service relies on third-party LLM and OCR API providers for document processing. By using the Service, you acknowledge and agree that:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>Your uploaded documents and data may be transmitted to and processed by third-party API providers.</li>
              <li>We have <strong>no control over</strong> the data handling, processing, storage, or security practices of third-party API providers.</li>
              <li>We are <strong>not responsible or liable</strong> for any data breach, loss, unauthorized access, or misuse of data that occurs at the third-party provider level.</li>
              <li>Third-party API providers are subject to their own terms of service and privacy policies.</li>
              <li>Service availability, accuracy, and performance depend on the third-party provider and may vary.</li>
              <li>We reserve the right to change, switch, or replace third-party API providers at any time without prior notice.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">4. Limitation of Liability & No Warranty</h2>
            <p>THE SERVICE IS PROVIDED "AS IS" AND "AS AVAILABLE" WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, ACCURACY, OR NON-INFRINGEMENT.</p>
            <p className="mt-2">To the maximum extent permitted by applicable law:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>We are <strong>not responsible</strong> for any data breaches, security incidents, unauthorized access, data corruption, or data loss arising from the use of our Service or third-party APIs.</li>
              <li>We are <strong>not liable</strong> for any direct, indirect, incidental, special, consequential, or punitive damages resulting from your use or inability to use the Service.</li>
              <li>We make <strong>no guarantees</strong> regarding the accuracy, completeness, or reliability of OCR output.</li>
              <li>We are <strong>not responsible</strong> for any decisions made based on the output of the Service.</li>
              <li>Our total liability shall not exceed the amount you have paid to us in the 30 days preceding the claim.</li>
              <li>We do <strong>not provide</strong> any guarantee of data security. While we implement reasonable security measures, we cannot guarantee that data transmitted or stored will be completely secure.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">5. User Responsibilities</h2>
            <p>You are solely responsible for:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>The content and legality of all documents you upload to the Service.</li>
              <li>Ensuring you have the right and authority to upload and process all documents.</li>
              <li>Maintaining the confidentiality of your account credentials.</li>
              <li>Backing up your own data and documents before and after processing.</li>
              <li>Complying with all applicable laws and regulations regarding the data you process.</li>
              <li>Not uploading sensitive, classified, or highly confidential documents unless you accept all associated risks.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">6. Cloud Storage Policy</h2>
            <p>Doculix provides temporary cloud storage for uploaded documents and processed results under the following terms:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li><strong>Free Tier:</strong> 50 MB of cloud storage included with all accounts at no additional cost.</li>
              <li><strong>Standard Plan ($10/mo):</strong> 500 MB of cloud storage.</li>
              <li><strong>Professional Plan ($20/mo):</strong> 1 GB of cloud storage.</li>
              <li>Storage limits apply to both uploaded source files and processed output files.</li>
              <li>Exceeding your storage limit may result in inability to upload new files until storage is freed.</li>
              <li>Storage allocation is per account and is non-transferable.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">7. Data Retention & Deletion Policy</h2>
            <p>We maintain the following data retention and automatic deletion policies:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li><strong>Automatic Deletion:</strong> All uploaded documents and processed results are automatically and permanently deleted after <strong>30 days</strong> from the date of upload/processing.</li>
              <li><strong>No Recovery:</strong> Once files are deleted (automatically or manually), they <strong>cannot be recovered</strong>. We do not maintain backups of user files beyond the 30-day retention period.</li>
              <li><strong>Manual Deletion:</strong> Users may delete their files at any time before the 30-day retention period expires.</li>
              <li><strong>Account Deletion:</strong> Upon account deletion, all associated data including files, job history, and personal information will be permanently deleted within 14 business days.</li>
              <li><strong>Inactive Accounts:</strong> Accounts inactive for more than 180 days may have their stored files deleted without prior notice.</li>
              <li>We reserve the right to delete files at any time if they violate our Terms of Service or applicable laws.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">8. Credits & Payment Terms</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li>1 credit = 1 page processed. Credits are non-refundable once used.</li>
              <li>Unused credits from subscription plans roll over for up to 12 months.</li>
              <li>Top-up credits do not expire.</li>
              <li>Gift card credits are subject to the same terms as top-up credits.</li>
              <li>We reserve the right to modify pricing with 30 days notice to existing subscribers.</li>
              <li>All payments are processed through third-party payment processors; we do not store credit card information.</li>
              <li>Refunds are issued at our sole discretion and only for unused credits.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">9. Prohibited Use</h2>
            <p>You agree not to use the Service to:</p>
            <ul className="list-disc pl-5 space-y-1.5 mt-2">
              <li>Process illegal, fraudulent, or stolen documents.</li>
              <li>Attempt to reverse-engineer, decompile, or extract the underlying algorithms or APIs.</li>
              <li>Overwhelm, disrupt, or abuse the Service infrastructure.</li>
              <li>Resell, redistribute, or sublicense the Service without written authorization.</li>
              <li>Upload malware, viruses, or malicious files.</li>
              <li>Violate the intellectual property rights of any third party.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">10. Indemnification</h2>
            <p>You agree to indemnify, defend, and hold harmless Doculix, its officers, directors, employees, agents, and affiliates from and against any and all claims, damages, losses, liabilities, costs, and expenses (including reasonable attorneys' fees) arising from your use of the Service, violation of these Terms, or violation of any applicable law or regulation.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">11. Service Modifications & Termination</h2>
            <ul className="list-disc pl-5 space-y-1.5">
              <li>We reserve the right to modify, suspend, or discontinue the Service (or any part thereof) at any time with or without notice.</li>
              <li>We may terminate or suspend your account immediately, without prior notice, for any reason including breach of these Terms.</li>
              <li>Upon termination, your right to use the Service ceases immediately and all stored data may be deleted.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">12. Governing Law & Dispute Resolution</h2>
            <p>These Terms shall be governed by and construed in accordance with applicable laws. Any disputes arising under these Terms shall be resolved through binding arbitration, and you waive your right to participate in class action lawsuits or class-wide arbitration.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">13. Changes to Terms</h2>
            <p>We reserve the right to update or modify these Terms at any time. Continued use of the Service after changes are posted constitutes acceptance of the revised Terms. We will make reasonable efforts to notify users of material changes via email or in-app notification.</p>
          </section>

          <section>
            <h2 className="text-lg font-bold text-foreground mb-2">14. Contact</h2>
            <p>For questions about these Terms, contact us at <span className="text-primary">legal@doculix.com</span>.</p>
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
            <Link to="/privacy" className="hover:text-primary">Privacy Policy</Link>
            <Link to="/terms" className="text-primary">Terms & Conditions</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default TermsPage;
