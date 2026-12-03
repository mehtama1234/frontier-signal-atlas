from pydantic import BaseModel


class Launch(BaseModel):
    blueprint_id: str
    inject_failure_on_node: str | None = None
    source_text: str | None = None
    router_mode: str = "local_replay"
