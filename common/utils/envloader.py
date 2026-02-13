def get_env_list(key, default=None, sep=','):
    if key is None:
        return default if default is not None else []
    return [x.strip() for x in key.split(sep) if x.strip()]
