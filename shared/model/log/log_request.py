from pydantic import BaseModel


class LogRequest(BaseModel):
    actor: str
    action: str
    target: str
    target_type: str


    @classmethod
    def create_log_request(cls, actor: str, target: str, target_type: str):
        return cls(actor=actor, action='CREATED', target=target, target_type=target_type)

    @classmethod
    def update_log_request(cls, actor: str, target: str, target_type: str):
        return cls(actor=actor, action='UPDATED', target=target, target_type=target_type)

    @classmethod
    def delete_log_request(cls, actor: str, target: str, target_type: str):
        return cls(actor=actor, action='DELETED', target=target, target_type=target_type)
    
    @classmethod
    def login_log_request(cls, actor: str, target: str, target_type: str):
        return cls(actor=actor, action='LOGIN', target=target, target_type=target_type)
