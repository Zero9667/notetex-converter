"""
Handles Mistral OCR API communication
"""

import base64
import logging
from pathlib import Path
from mistralai import Mistral

logger = logging.getLogger(__name__)


class OCREngine:
    """Wrapper for Mistral OCR API"""
    
    def __init__(self, api_key: str):
        self.client = Mistral(api_key=api_key)
    
    def process_pdf(self, pdf_path: Path, include_images: bool = True) -> dict:
        """
        Extract text and images from PDF
        
        Args:
            pdf_path: Path to PDF file
            include_images: Whether to extract embedded images
            
        Returns:
            OCR result dictionary with pages
        """
        logger.info(f"Starting OCR on {pdf_path}")
        
        # Encode PDF
        pdf_base64 = self._encode_pdf(pdf_path)
        
        # Call OCR API
        response = self.client.ocr.process(
            model="mistral-ocr-latest",
            document={
                "type": "document_url",
                "document_url": f"data:application/pdf;base64,{pdf_base64}"
            },
            include_image_base64=include_images
        )
        
        result = response.model_dump()
        pages = result.get('pages', [])
        
        logger.info(f"OCR complete: {len(pages)} pages extracted")
        
        # Log image counts
        for i, page in enumerate(pages):
            img_count = len(page.get('images', []))
            logger.debug(f"Page {i+1}: {img_count} images found")
        
        return result
    
    @staticmethod
    def _encode_pdf(pdf_path: Path) -> str:
        """Encode PDF to base64"""
        with open(pdf_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')
