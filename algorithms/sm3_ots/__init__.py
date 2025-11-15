"""
SM3-OTS: 基于国密算法SM3的紧凑型后量子一次签名方案
"""

__version__ = "1.0.0"

from .keygen import keygen
from .sign import sign
from .verify import verify
from .utils import compute_message_digest

__all__ = [
    'keygen',
    'sign',
    'verify',
    'compute_message_digest',
]

