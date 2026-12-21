def is_number(s):
    try:
        float(s)
        return True
    except Exception:
        return False
