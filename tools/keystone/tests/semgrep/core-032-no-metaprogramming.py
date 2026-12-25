import importlib


def handle(obj, name, value, fields):
    # ruleid: core-032-no-metaprogramming-python
    getattr(obj, name)()
    # ruleid: core-032-no-metaprogramming-python
    setattr(obj, name, value)
    # ruleid: core-032-no-metaprogramming-python
    plugin = importlib.import_module(name)
    # ruleid: core-032-no-metaprogramming-python
    eval(value)
    # ok: core-032-no-metaprogramming-python
    label = getattr(obj, name, None)
    # ok: core-032-no-metaprogramming-python
    rows = [getattr(obj, field) for field in fields]
    # ok: core-032-no-metaprogramming-python
    setattr(obj, "ready", True)
    # ok: core-032-no-metaprogramming-python
    getattr(obj, "close")()
    return label, rows, plugin
