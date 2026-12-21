"""traceback-to-fix: paste an error, get a plain-English cause and fix.

Offline, no API key, standard library only.
"""

from .core import Explanation, explain

__all__ = ["Explanation", "explain"]
__version__ = "1.0.0"
