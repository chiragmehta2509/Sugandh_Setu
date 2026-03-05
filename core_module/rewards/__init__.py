"""
Rewards module for points calculation, milestone tracking, and rewards management.
"""

from core_module.rewards.points_engine import (
    PointsEngine,
    PointsTransaction,
    Milestone,
    MilestoneProgress
)
from core_module.rewards.certificate_generator import (
    CertificateGenerator,
    Certificate
)

__all__ = [
    'PointsEngine',
    'PointsTransaction',
    'Milestone',
    'MilestoneProgress',
    'CertificateGenerator',
    'Certificate'
]
