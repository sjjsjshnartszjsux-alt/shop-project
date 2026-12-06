import logging
FORMAT = "%(asctime)s | %(levelname)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def maek_logger(name, file_name, level):
    log = logging.getLogger(name)
    if log.handlers:
        return log
    log.setLevel(level)
    han = logging.FileHandler(file_name,encoding="utf-8")
    han.setFormatter(logging.Formatter(FORMAT,datefmt=DATE_FORMAT))
    log.addHandler(han)
    log.propagate = False
    return log