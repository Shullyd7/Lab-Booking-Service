

import logging

logger = logging.getLogger(__name__)


def notify_result_ready(test_request):
    """Stub: replace with real delivery (email / SMS / push) when needed."""
    patient = test_request.patient
    msg = (
        f"[NOTIFICATION STUB] Result ready — "
        f"patient: '{patient.username}', "
        f"test: '{test_request.test_name}', "
        f"request_id: {test_request.pk}"
    )
    logger.info(msg)
    print(msg)
