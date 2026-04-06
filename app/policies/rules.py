
POLICY_RULES = {
    "workflow:create": {
        "allowed_roles": ["admin", "manager"],
        "conditions": []
    },
    "workflow:view": {
        "allowed_roles": ["admin", "manager", "employee"],
        "conditions": []
    },
    "workflow:approve": {
        "allowed_roles": ["admin", "manager"],
        "conditions": ["is_not_creator"]
    },
    "workflow:delete": {
        "allowed_roles": ["admin"],
        "conditions": []
    },
    "audit:view": {
        "allowed_roles": ["admin", "manager"],
        "conditions": []
    }
}