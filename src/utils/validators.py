"""
LaTeX validation using subprocess
"""

import subprocess
import logging
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)


class LatexValidator:
    """Validates LaTeX compilation"""
    
    @staticmethod
    def validate(tex_file: Path, timeout: int = 30) -> Tuple[bool, str]:
        """
        Compile LaTeX to check for errors
        
        Args:
            tex_file: Path to .tex file
            timeout: Max seconds to wait
            
        Returns:
            (success, error_message)
        """
        try:
            result = subprocess.run(
                ['pdflatex', '-interaction=nonstopmode', str(tex_file)],
                cwd=tex_file.parent,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                logger.info(f"✓ LaTeX compilation successful: {tex_file.name}")
                return True, ""
            else:
                error = LatexValidator._parse_errors(result.stdout)
                logger.warning(f"✗ LaTeX compilation failed: {error}")
                return False, error
                
        except FileNotFoundError:
            msg = "pdflatex not found. Install LaTeX distribution (TeX Live/MiKTeX)"
            logger.error(msg)
            return False, msg
            
        except subprocess.TimeoutExpired:
            msg = f"LaTeX compilation timed out after {timeout}s"
            logger.error(msg)
            return False, msg
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return False, str(e)
    
    @staticmethod
    def _parse_errors(output: str) -> str:
        """Extract relevant error messages from LaTeX output"""
        lines = output.split('\n')
        errors = []
        
        for i, line in enumerate(lines):
            if line.startswith('!'):
                # Error line
                errors.append(line)
                # Add next 2 lines for context
                if i + 1 < len(lines):
                    errors.append(lines[i + 1])
                if i + 2 < len(lines):
                    errors.append(lines[i + 2])
        
        return '\n'.join(errors[:10]) if errors else "Unknown error"
