import logging
from config.settings import LOG_DIR
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', handlers=[logging.FileHandler(LOG_DIR/'friday.log', encoding='utf-8'), logging.StreamHandler()])
logger=logging.getLogger('friday')
