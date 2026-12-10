"""topframe-detect: explainable AI-text detection.

No model download, no network, no dependencies. Scores text with 16
stylometric features and shows the signals behind the number.

    from topframe_detect import detect
    detect("some text")   -> {"score": 87.2, "verdict": "likely AI", ...}
"""

from .detect import detect

__version__ = "0.1.0"
__all__ = ["detect", "__version__"]