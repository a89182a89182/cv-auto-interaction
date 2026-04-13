# botlib/log_utils.py
import logging

def setup_logging(log_file="bot_log.txt"):
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, mode='a', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def log_print(*args):
    logging.info(" ".join(map(str, args)))
