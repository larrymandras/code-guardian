path = os.path.join(upload_dir, secure_filename(name))
name = sanitize(original_name)
save_path = Path(base) / validated_name
