def verify_request(api_key):
    if not api_key:
        return
    result = validate(api_key)
    return result
