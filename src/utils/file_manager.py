"""
File operations and path handling
"""

import base64
import logging
from pathlib import Path
from typing import List, Dict
from PIL import Image
from io import BytesIO

logger = logging.getLogger(__name__)


class FileManager:
    """Handles file operations for the converter"""
    
    @staticmethod
    def save_page_images(page: Dict, page_num: int, images_dir: Path) -> List[Path]:
        """
        Extract and save images from a page
        
        Args:
            page: Page dictionary from OCR result
            page_num: Page number
            images_dir: Directory to save images
            
        Returns:
            List of saved image paths
        """
        images_dir.mkdir(parents=True, exist_ok=True)
        
        image_entries = page.get('images', [])
        saved_paths = []
        
        logger.debug(f"Processing {len(image_entries)} images for page {page_num}")
        
        for img_idx, img_dict in enumerate(image_entries):
            try:
                # Check for base64 data
                if 'image_base64' not in img_dict:
                    logger.warning(f"Page {page_num} img {img_idx+1}: missing image_base64")
                    continue
                
                img_b64 = img_dict['image_base64']
                
                # Handle different base64 formats
                if img_b64.startswith('data:'):
                    # Format: data:image/png;base64,iVBORw0KGgo...
                    img_b64_data = img_b64.split(',', 1)[1]
                else:
                    # Format: iVBORw0KGgo...
                    img_b64_data = img_b64
                
                # Decode and open image
                img_data = base64.b64decode(img_b64_data)
                img = Image.open(BytesIO(img_data))
                
                # Save as PNG
                img_path = images_dir / f"page_{page_num:03d}_img_{img_idx+1:02d}.png"
                img.save(img_path)
                
                saved_paths.append(img_path)
                logger.debug(f"✓ Saved {img_path.name}")
                
            except Exception as e:
                logger.error(f"Failed to save page {page_num} img {img_idx+1}: {e}")
        
        logger.info(f"Saved {len(saved_paths)}/{len(image_entries)} images for page {page_num}")
        return saved_paths
    
    @staticmethod
    def setup_output_structure(base_dir: Path) -> Dict[str, Path]:
        """
        Create output directory structure
        
        Args:
            base_dir: Base output directory
            
        Returns:
            Dictionary with paths to subdirectories
        """
        paths = {
            'base': base_dir,
            'images': base_dir / 'images',
            'pages': base_dir / 'pages',
            'cache': base_dir.parent / '.cache'
        }
        
        for path in paths.values():
            path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Output structure created at {base_dir}")
        return paths
