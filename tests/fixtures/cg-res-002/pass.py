data = await request.read(MAX_BODY_SIZE)
content = body.read(1024 * 1024)
chunk = file.read()
