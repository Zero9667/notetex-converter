"""
Orchestrates the entire conversion pipeline with progress callbacks
"""

import logging
from pathlib import Path
from typing import Callable, Optional, List, Dict
from dataclasses import dataclass

from .ocr_engine import OCREngine
from .latex_converter import LatexConverter
from .latex_refiner import LatexRefiner
from .exporter import Exporter
from .cache_manager import CacheManager
from ..utils.file_manager import FileManager

logger = logging.getLogger(__name__)


@dataclass
class ConversionConfig:
    """Configuration for conversion process"""
    pdf_path: Path
    output_dir: Path
    formats: List[str]  # ['tex', 'md', 'docx']
    start_page: int = 1
    end_page: Optional[int] = None
    skip_refinement: bool = False
    use_cache: bool = True


class ConversionManager:
    """Manages the complete conversion pipeline"""
    
    def __init__(self, api_key: str, progress_callback: Optional[Callable] = None):
        """
        Args:
            api_key: Mistral API key
            progress_callback: Function(message: str, progress: float) for updates
        """
        self.api_key = api_key
        self.progress_callback = progress_callback or self._default_callback
        
        # Initialize components
        self.ocr = OCREngine(api_key)
        self.converter = LatexConverter(api_key)
        self.refiner = LatexRefiner(api_key)
        self.exporter = Exporter()
        self.cache = CacheManager()
        self.file_mgr = FileManager()
        
    def _default_callback(self, message: str, progress: float):
        """Default callback just logs"""
        logger.info(f"[{progress:.1%}] {message}")
    
    def _update_progress(self, message: str, current: int, total: int):
        """Helper to calculate and send progress"""
        progress = current / total if total > 0 else 0
        self.progress_callback(message, progress)
    
    def convert(self, config: ConversionConfig) -> Dict:
        """
        Main conversion method
        
        Returns:
            Dict with results and statistics
        """
        try:
            results = {
                'success': False,
                'pages_processed': 0,
                'images_extracted': 0,
                'output_files': [],
                'errors': []
            }
            
            # Step 1: OCR extraction
            self._update_progress("Starting OCR extraction...", 0, 100)
            
            ocr_result = self.ocr.process_pdf(
                config.pdf_path,
                include_images=True
            )
            
            pages = ocr_result.get('pages', [])
            total_pages = len(pages)
            
            if not pages:
                raise ValueError("OCR returned no pages")
            
            # Apply page range filter
            if config.end_page:
                pages = pages[config.start_page-1:config.end_page]
            else:
                pages = pages[config.start_page-1:]
            
            logger.info(f"Processing {len(pages)} pages (from {total_pages} total)")
            
            # Step 2: Process each page
            processed_pages = []
            
            for i, page in enumerate(pages):
                page_num = config.start_page + i
                
                try:
                    self._update_progress(
                        f"Processing page {page_num}...",
                        i * 2,
                        len(pages) * 2
                    )
                    
                    # Save images
                    image_paths = self.file_mgr.save_page_images(
                        page, page_num, config.output_dir / "images"
                    )
                    results['images_extracted'] += len(image_paths)
                    
                    # Convert to LaTeX
                    markdown = page.get('markdown', '')
                    
                    # Check cache
                    cache_key = f"page_{page_num}_{hash(markdown)}"
                    
                    if config.use_cache:
                        latex = self.cache.get(cache_key)
                    else:
                        latex = None
                    
                    if not latex:
                        latex = self.converter.convert(
                            markdown, 
                            image_paths, 
                            page_num
                        )
                        if config.use_cache:
                            self.cache.set(cache_key, latex)
                    
                    # Refine LaTeX
                    if not config.skip_refinement:
                        self._update_progress(
                            f"Refining page {page_num}...",
                            i * 2 + 1,
                            len(pages) * 2
                        )
                        latex = self.refiner.refine(latex, page_num)
                    
                    # Save page LaTeX
                    page_file = config.output_dir / "pages" / f"page_{page_num:03d}.tex"
                    page_file.parent.mkdir(parents=True, exist_ok=True)
                    page_file.write_text(latex, encoding='utf-8')
                    
                    processed_pages.append({
                        'number': page_num,
                        'markdown': markdown,
                        'latex': latex,
                        'images': image_paths,
                        'file': page_file
                    })
                    
                    results['pages_processed'] += 1
                    
                except Exception as e:
                    error_msg = f"Error processing page {page_num}: {e}"
                    logger.error(error_msg, exc_info=True)
                    results['errors'].append(error_msg)
                    # Continue with next page
            
            # Step 3: Export to requested formats
            self._update_progress("Exporting documents...", 95, 100)
            
            output_files = self.exporter.export_all(
                processed_pages,
                config.output_dir,
                config.formats
            )
            
            results['output_files'] = output_files
            results['success'] = True
            
            self._update_progress("Conversion complete!", 100, 100)
            
            return results
            
        except Exception as e:
            logger.error(f"Conversion failed: {e}", exc_info=True)
            self.progress_callback(f"Error: {e}", 0)
            raise
