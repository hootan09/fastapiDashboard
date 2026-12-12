import logging

logger = logging.getLogger(__name__)


def some_operation():
    logger.info("Starting operation")

    try:
        # Application logic
        pass

    except Exception:
        logger.exception("Operation failed")
        raise


# logger.exception() automatically includes the exception traceback.