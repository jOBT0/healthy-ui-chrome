from importlib import import_module

__all__: list[str] = []


def _safe_import(module: str, symbols: list[str]) -> None:
    try:
        mod = import_module(f"{__name__}.{module}")
    except ModuleNotFoundError:
        return

    for symbol in symbols:
        if hasattr(mod, symbol):
            globals()[symbol] = getattr(mod, symbol)
            __all__.append(symbol)


_safe_import("youtube", ["fetch_details", "fetch_replayed", "fetch_relevant_transcript"])
_safe_import("news", ["fetch_headlines"])
_safe_import("factcheck", ["fetch_claims"])
