class ServiceError(Exception):
    pass


class ResourceNotFoundError(ServiceError):
    pass


class PermissionDeniedError(ServiceError):
    pass


class ResourceConflictError(ServiceError):
    pass


class InvalidOperationError(ServiceError):
    pass
