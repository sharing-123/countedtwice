"""Find arrays that appear in two expression datasets before you call one of them external validation."""

from .core import CountedTwiceError, compare, read, same_file

__all__ = ["CountedTwiceError", "compare", "read", "same_file"]
__version__ = "0.1.0"
