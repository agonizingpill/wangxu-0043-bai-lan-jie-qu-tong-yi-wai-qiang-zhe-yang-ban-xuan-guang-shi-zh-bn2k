"""Run quantile regressions in the worker process."""
from core.errors import DomainError
from domain.glare_worker import estimate


def run(conn,kind,payload):
    if kind=="estimate_facade_q90":
        return estimate(conn,payload["code"])
    raise DomainError(422,"Unknown glare pilot worker task")
