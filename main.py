#!/usr/bin/env python3
import sys
from pathlib import Path

# Aggiungi la root del progetto al path (non src, ma la cartella sopra)
ROOT_DIR = Path(__file__).parent
sys.path.insert(0, str(ROOT_DIR))

# Importa usando il prefisso src.
from src.ui.app_window import NoteTezApp
from src.utils.logger import setup_logger

def main():
    logger = setup_logger()
    logger.info("Starting NoteTex Converter")
    try:
        app = NoteTezApp()
        app.mainloop()
    except Exception as e:
        logger.error(f"Application crashed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
