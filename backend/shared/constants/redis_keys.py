def jwt_blacklist(jti: str) -> str:
    return f"jwt:blacklist:{jti}"


def rbac_user_roles(user_id: str) -> str:
    return f"rbac:roles:{user_id}"


def rbac_user_permissions(user_id: str) -> str:
    return f"rbac:permissions:{user_id}"


def refresh_token_family(session_id: str) -> str:
    return f"session:family:{session_id}"


def refresh_session(user_id: str, session_id: str) -> str:
    return f"session:refresh:{user_id}:{session_id}"


def login_rate_limit(identifier: str) -> str:
    return f"ratelimit:login:{identifier}"


def otp_signup(email: str) -> str:
    return f"otp:signup:{email}"


def otp_attempts(otp_id: str) -> str:
    return f"otp:attempts:{otp_id}"


def otp_resend_cooldown(email: str, purpose: str) -> str:
    return f"otp:resend:cooldown:{purpose}:{email}"


def otp_resend_rate_limit(email: str) -> str:
    return f"ratelimit:otp:resend:{email}"


def otp_storage(email: str, purpose: str) -> str:
    return f"otp:store:{purpose}:{email}"


def forgot_password_rate_limit(email: str) -> str:
    return f"ratelimit:forgot_password:{email}"


def password_reset_token(token_hash: str) -> str:
    return f"password:reset:{token_hash}"


def session_cache(user_id: str, session_id: str) -> str:
    return f"session:cache:{user_id}:{session_id}"


def user_profile(user_id: str) -> str:
    return f"user:profile:{user_id}"


def tenant_rbac(tenant_id: str, user_id: str) -> str:
    return f"tenant:rbac:{tenant_id}:{user_id}"


def doc_meta(document_id: str) -> str:
    return f"doc:meta:{document_id}"


def index_job(job_id: str) -> str:
    return f"index:job:{job_id}"


def rag_query(cache_hash: str) -> str:
    return f"rag:query:{cache_hash}"


def chat_session_context(session_id: str) -> str:
    return f"chat:session:{session_id}:context"


def notification_dedup(event_id: str) -> str:
    return f"notif:dedup:{event_id}"
