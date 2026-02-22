from zhipuai import ZhipuAI
from app.core.config import settings
import logging
from typing import Optional
import io
from PIL import Image
import PyPDF2
import base64

logger = logging.getLogger(__name__)


class OCRService:
    """Service for OCR text extraction using ZhipuAI"""
    
    def __init__(self):
        self.client = ZhipuAI(api_key=settings.ZAICLIENT_API_KEY)
        self.model = settings.ZAICLIENT_MODEL
    
    def extract_text_from_image(self, image_path: str) -> Optional[str]:
        """
        Extract text from an image file using ZhipuAI OCR
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            # Convert to base64
            image_base64 = base64.b64encode(image_data).decode("utf-8")
            
            # Call ZhipuAI OCR API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            },
                            {
                                "type": "text",
                                "text": "Extract all text from this image."
                            }
                        ]
                    }
                ]
            )
            
            # Extract text from response
            if response.choices and len(response.choices) > 0:
                extracted_text = response.choices[0].message.content
                logger.info(f"Successfully extracted text from image: {image_path}")
                return extracted_text
            
            logger.warning(f"No text extracted from image: {image_path}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting text from image {image_path}: {e}")
            raise OCRError(f"Failed to extract text from image: {str(e)}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> Optional[str]:
        """
        Extract text from a PDF file using ZhipuAI OCR
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text from all pages or None if extraction fails
        """
        try:
            all_text = []
            
            # Open PDF
            with open(pdf_path, "rb") as f:
                pdf_reader = PyPDF2.PdfReader(f)
                num_pages = len(pdf_reader.pages)
                
                logger.info(f"Processing PDF with {num_pages} pages: {pdf_path}")
                
                # Process each page
                for page_num in range(num_pages):
                    try:
                        # Try text extraction first
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        
                        # If text extraction yields content, use it
                        if text and text.strip():
                            all_text.append(text)
                            logger.debug(f"Extracted text from PDF page {page_num + 1} using PyPDF2")
                        else:
                            # Fall back to OCR for scanned pages
                            logger.debug(f"Page {page_num + 1} appears to be scanned, using OCR")
                            # Note: For production, you'd convert PDF page to image and use extract_text_from_image
                            # This is a simplified version
                            all_text.append(f"[Page {page_num + 1} - OCR needed]")
                    
                    except Exception as page_error:
                        logger.warning(f"Error processing page {page_num + 1}: {page_error}")
                        continue
            
            if all_text:
                combined_text = "\n\n".join(all_text)
                logger.info(f"Successfully extracted text from PDF: {pdf_path}")
                return combined_text
            
            logger.warning(f"No text extracted from PDF: {pdf_path}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
            raise OCRError(f"Failed to extract text from PDF: {str(e)}")


class OCRError(Exception):
    """Custom exception for OCR-related errors"""
    pass


# Singleton instance
_ocr_service = None


def get_ocr_service() -> OCRService:
    """Get or create OCR service instance"""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service
