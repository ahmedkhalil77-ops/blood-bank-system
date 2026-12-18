from database import queries

def log_action(user_id, username, role, action, details=""):
    queries.log_action(user_id, username, role, action, details)

def get_audit_logs(keyword=""):
    return queries.get_audit_logs(keyword)