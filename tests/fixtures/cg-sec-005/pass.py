def verify_request(api_key):
    if not api_key:
        raise AuthError("Missing API key")
    result = validate(api_key)
    return result
