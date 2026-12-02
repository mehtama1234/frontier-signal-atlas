from pydantic import BaseModel


class Launch(BaseModel):
    blueprint_id: str
    inject_failure_on_node: str | None = None
