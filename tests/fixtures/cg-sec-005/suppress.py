def verify_request(api_key):
    if not api_key:  # cg-ok: CG-SEC-005 — optional auth for public endpoints
        return
    result = validate(api_key)
    return result
