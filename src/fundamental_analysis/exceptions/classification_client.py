class ClassificationClientError(Exception):
    retryable = False


class RetryableClassificationClientError(ClassificationClientError):
    retryable = True


class ClassificationRefusedError(ClassificationClientError):
    pass


class IncompleteClassificationError(ClassificationClientError):
    pass
