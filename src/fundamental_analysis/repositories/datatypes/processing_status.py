from enum import Enum


class ProcessingStatus(Enum):
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"
    AWAITING_MANUAL_CLASSIFICATION = "Awaiting Manual Classification"
