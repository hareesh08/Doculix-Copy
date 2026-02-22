"""
Email service for sending notifications using SMTP.
Implements graceful degradation when SMTP is not configured.
"""
import logging
from typing import Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from sqlalchemy.orm import Session

from app.models.smtp_config import SMTPConfig
from app.core.security import decrypt_secret

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails with SMTP"""
    
    def __init__(self):
        self.smtp_config: Optional[SMTPConfig] = None
    
    def _load_smtp_config(self, db: Session) -> Optional[SMTPConfig]:
        """
        Load SMTP configuration from database.
        
        Args:
            db: Database session
            
        Returns:
            SMTPConfig if configured, None otherwise
        """
        try:
            config = db.query(SMTPConfig).first()
            return config
        except Exception as e:
            logger.error(f"Failed to load SMTP config: {e}")
            return None
    
    async def send_email(
        self,
        db: Session,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None
    ) -> bool:
        """
        Send an email using configured SMTP settings.
        Implements graceful degradation when SMTP is not configured.
        
        Args:
            db: Database session
            to_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
            text_body: Optional plain text email body
            
        Returns:
            True if email sent successfully, False otherwise
        """
        # Load SMTP config
        smtp_config = self._load_smtp_config(db)
        
        if not smtp_config:
            logger.info("SMTP not configured, skipping email notification")
            return False
        
        try:
            # Decrypt SMTP password
            smtp_password = decrypt_secret(smtp_config.password_encrypted)
            
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = smtp_config.from_email
            message["To"] = to_email
            message["Subject"] = subject
            
            # Add text body if provided
            if text_body:
                text_part = MIMEText(text_body, "plain")
                message.attach(text_part)
            
            # Add HTML body
            html_part = MIMEText(html_body, "html")
            message.attach(html_part)
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=smtp_config.host,
                port=smtp_config.port,
                username=smtp_config.username,
                password=smtp_password,
                use_tls=smtp_config.use_tls,
                start_tls=smtp_config.use_tls
            )
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}", exc_info=True)
            return False
    
    def create_job_completion_email(
        self,
        job_name: str,
        status: str,
        download_links: dict
    ) -> tuple[str, str]:
        """
        Create job completion email template.
        
        Args:
            job_name: Name of the completed job
            status: Job status (completed/failed)
            download_links: Dict with 'excel' and 'csv' download URLs
            
        Returns:
            Tuple of (html_body, text_body)
        """
        # Determine status message and color
        if status == "completed":
            status_message = "Your job has completed successfully!"
            status_color = "#28a745"  # Green
        else:
            status_message = "Your job has failed."
            status_color = "#dc3545"  # Red
        
        # Create HTML body
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background-color: {status_color};
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 5px 5px 0 0;
        }}
        .content {{
            background-color: #f9f9f9;
            padding: 20px;
            border: 1px solid #ddd;
            border-top: none;
        }}
        .job-info {{
            background-color: white;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
            border-left: 4px solid {status_color};
        }}
        .download-section {{
            margin: 20px 0;
        }}
        .download-button {{
            display: inline-block;
            padding: 12px 24px;
            margin: 5px;
            background-color: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            font-weight: bold;
        }}
        .download-button:hover {{
            background-color: #0056b3;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>OCR Processing System</h1>
        </div>
        <div class="content">
            <h2>{status_message}</h2>
            
            <div class="job-info">
                <p><strong>Job Name:</strong> {job_name}</p>
                <p><strong>Status:</strong> {status.upper()}</p>
            </div>
"""
        
        # Add download links if job completed successfully
        if status == "completed" and download_links:
            html_body += """
            <div class="download-section">
                <h3>Download Your Results</h3>
                <p>Your extracted data is ready for download in the following formats:</p>
"""
            
            if download_links.get("excel"):
                html_body += f"""
                <a href="{download_links['excel']}" class="download-button">
                    📊 Download Excel
                </a>
"""
            
            if download_links.get("csv"):
                html_body += f"""
                <a href="{download_links['csv']}" class="download-button">
                    📄 Download CSV
                </a>
"""
            
            html_body += """
            </div>
"""
        
        html_body += """
            <p>Thank you for using our OCR Processing System!</p>
        </div>
        <div class="footer">
            <p>This is an automated message. Please do not reply to this email.</p>
        </div>
    </div>
</body>
</html>
"""
        
        # Create plain text body
        text_body = f"""
OCR Processing System - Job Notification

{status_message}

Job Name: {job_name}
Status: {status.upper()}
"""
        
        if status == "completed" and download_links:
            text_body += "\nDownload Your Results:\n"
            if download_links.get("excel"):
                text_body += f"Excel: {download_links['excel']}\n"
            if download_links.get("csv"):
                text_body += f"CSV: {download_links['csv']}\n"
        
        text_body += "\nThank you for using our OCR Processing System!\n"
        text_body += "\nThis is an automated message. Please do not reply to this email."
        
        return html_body, text_body


# Global email service instance
email_service = EmailService()
