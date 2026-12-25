import json


def load(path):
    # ruleid: core-008-no-swallowed-except-python
    try:
        return json.loads(path.read_text())
    except Exception:
        pass
    # ruleid: core-008-no-swallowed-except-python
    try:
        path.unlink()
    except:
        pass
    # ok: core-008-no-swallowed-except-python
    try:
        path.unlink()
    except FileNotFoundError:
        pass
    # ok: core-008-no-swallowed-except-python
    try:
        import orjson
    except ImportError:
        pass
    return None
