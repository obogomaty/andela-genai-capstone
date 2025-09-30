class AIException(Exception):
    pass


class PromptInjectionException(AIException):
    pass


class QuotaExceededException(AIException):
    pass
