"""
Points Engine for calculating and awarding points for waste submissions.

This module handles:
- Points calculation (20 points per kg, 2 decimal precision)
- Atomic points awarding with database transactions
- Milestone tracking (500 points certificate, 1000 points gift hamper)
- Points balance and history queries
- Duplicate prevention for submission points
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any
from decimal import Decimal, ROUND_HALF_UP

from core_module.database.manager import DatabaseManager


logger = logging.getLogger(__name__)


# Data models
@dataclass
class PointsTransaction:
    """Represents a points transaction record."""
    transaction_id: str
    user_id: str
    submission_id: str
    points_awarded: int
    balance_after: int
    created_at: datetime


@dataclass
class Milestone:
    """Represents a milestone reward threshold."""
    milestone_id: str
    points_threshold: int
    reward_type: str  # 'certificate', 'gift_hamper'
    description: str


@dataclass
class MilestoneProgress:
    """Represents user's progress toward next milestone."""
    current_points: int
    next_milestone: int
    points_needed: int
    progress_percentage: float
    achieved_milestones: List[Milestone]


class PointsEngine:
    """
    Points Engine for calculating and awarding points for waste submissions.
    
    Responsibilities:
    - Calculate points at 20 points per kilogram with 2 decimal precision
    - Award points atomically with submission completion
    - Track milestone achievements (500 points, 1000 points)
    - Maintain points transaction history
    - Prevent duplicate points awards
    """
    
    POINTS_PER_KG = 20
    MILESTONE_THRESHOLDS = [500, 1000]
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize points engine with database manager dependency.
        
        Args:
            db_manager: DatabaseManager instance for database operations
        """
        self.db_manager = db_manager
        logger.info("PointsEngine initialized")
    
    def calculate_points(self, weight_kg: float) -> int:
        """
        Calculate points for waste weight.
        
        Points are calculated at 20 points per kilogram.
        Weight is rounded to 2 decimal places before calculation.
        
        Args:
            weight_kg: Weight in kilograms (must be positive)
            
        Returns:
            Points awarded (integer)
            
        Raises:
            ValueError: If weight_kg is not positive
            
        Example:
            >>> engine.calculate_points(2.5)
            50
            >>> engine.calculate_points(1.234)
            25  # 1.23 kg * 20 = 24.6, rounded to 25
        """
        if weight_kg <= 0:
            raise ValueError(f"Weight must be positive, got {weight_kg}")
        
        # Round weight to 2 decimal places
        weight_decimal = Decimal(str(weight_kg)).quantize(
            Decimal('0.01'),
            rounding=ROUND_HALF_UP
        )
        
        # Calculate points (20 per kg)
        points_decimal = weight_decimal * Decimal(str(self.POINTS_PER_KG))
        
        # Round to nearest integer
        points = int(points_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        
        logger.debug(f"Calculated {points} points for {weight_decimal} kg")
        return points
    
    def award_points(
        self,
        user_id: str,
        submission_id: str,
        weight_kg: float
    ) -> PointsTransaction:
        """
        Award points for submission and check milestones.
        
        This operation is atomic - points and submission completion are
        committed together in a database transaction. If the transaction
        fails, all changes are rolled back.
        
        Args:
            user_id: User UUID
            submission_id: Submission UUID
            weight_kg: Weight in kilograms
            
        Returns:
            PointsTransaction object with transaction details
            
        Raises:
            ValueError: If weight_kg is not positive
            QueryExecutionError: If database operation fails
            TransactionError: If transaction commit/rollback fails
            
        Note:
            Duplicate submissions are prevented by unique constraint on submission_id
        """
        # Calculate points
        points = self.calculate_points(weight_kg)
        
        # Begin atomic transaction
        transaction = self.db_manager.begin_transaction()
        
        try:
            with transaction:
                # Get current balance
                current_balance = self._get_balance_in_transaction(transaction, user_id)
                new_balance = current_balance + points
                
                # Insert points transaction
                insert_query = """
                    INSERT INTO points_transactions 
                        (user_id, submission_id, points_awarded, balance_after)
                    VALUES 
                        (%(user_id)s, %(submission_id)s, %(points)s, %(balance)s)
                    RETURNING transaction_id, created_at
                """
                
                result = transaction.execute(
                    insert_query,
                    {
                        'user_id': user_id,
                        'submission_id': submission_id,
                        'points': points,
                        'balance': new_balance
                    }
                )
                
                if not result.rows:
                    raise Exception("Failed to insert points transaction")
                
                transaction_id = result.rows[0]['transaction_id']
                created_at = result.rows[0]['created_at']
                
                # Check for milestone achievements
                milestone = self._check_milestone_in_transaction(
                    transaction,
                    user_id,
                    current_balance,
                    new_balance
                )
                
                # Transaction commits automatically on context exit
                
                logger.info(
                    f"Awarded {points} points to user {user_id} for submission {submission_id}. "
                    f"New balance: {new_balance}"
                )
                
                if milestone:
                    logger.info(
                        f"User {user_id} achieved milestone: {milestone.reward_type} "
                        f"at {milestone.points_threshold} points"
                    )
                
                return PointsTransaction(
                    transaction_id=str(transaction_id),
                    user_id=user_id,
                    submission_id=submission_id,
                    points_awarded=points,
                    balance_after=new_balance,
                    created_at=created_at
                )
                
        except Exception as e:
            logger.error(f"Failed to award points: {e}")
            raise
        finally:
            # Return connection to pool
            self.db_manager.return_connection(transaction.connection)
    
    def get_user_balance(self, user_id: str) -> int:
        """
        Get current points balance for user.
        
        Uses materialized view for fast lookup with caching.
        
        Args:
            user_id: User UUID
            
        Returns:
            Current points balance (0 if user has no transactions)
        """
        query = "SELECT get_user_points_balance(%(user_id)s) as balance"
        
        result = self.db_manager.execute_query(
            query,
            {'user_id': user_id}
        )
        
        balance = result.rows[0]['balance'] if result.rows else 0
        logger.debug(f"User {user_id} balance: {balance} points")
        
        return balance
    
    def get_points_history(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 50
    ) -> List[PointsTransaction]:
        """
        Get paginated points transaction history for user.
        
        Args:
            user_id: User UUID
            page: Page number (1-indexed)
            page_size: Number of transactions per page (default: 50)
            
        Returns:
            List of PointsTransaction objects in reverse chronological order
            
        Raises:
            ValueError: If page or page_size is invalid
        """
        if page < 1:
            raise ValueError(f"Page must be >= 1, got {page}")
        if page_size < 1 or page_size > 100:
            raise ValueError(f"Page size must be between 1 and 100, got {page_size}")
        
        offset = (page - 1) * page_size
        
        query = """
            SELECT 
                transaction_id,
                user_id,
                submission_id,
                points_awarded,
                balance_after,
                created_at
            FROM points_transactions
            WHERE user_id = %(user_id)s
            ORDER BY created_at DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        
        result = self.db_manager.execute_query(
            query,
            {
                'user_id': user_id,
                'limit': page_size,
                'offset': offset
            }
        )
        
        transactions = [
            PointsTransaction(
                transaction_id=str(row['transaction_id']),
                user_id=str(row['user_id']),
                submission_id=str(row['submission_id']),
                points_awarded=row['points_awarded'],
                balance_after=row['balance_after'],
                created_at=row['created_at']
            )
            for row in result.rows
        ]
        
        logger.debug(
            f"Retrieved {len(transactions)} transactions for user {user_id} "
            f"(page {page}, size {page_size})"
        )
        
        return transactions
    
    def check_milestone(self, user_id: str, new_balance: int) -> Optional[Milestone]:
        """
        Check if user reached a milestone with new balance.
        
        This is a public method that can be called independently.
        For use within transactions, use _check_milestone_in_transaction.
        
        Args:
            user_id: User UUID
            new_balance: New points balance after transaction
            
        Returns:
            Milestone object if milestone was reached, None otherwise
        """
        # Get previous balance
        query = """
            SELECT balance_after
            FROM points_transactions
            WHERE user_id = %(user_id)s
            ORDER BY created_at DESC
            LIMIT 2
        """
        
        result = self.db_manager.execute_query(query, {'user_id': user_id})
        
        if len(result.rows) < 2:
            # First transaction, check from 0
            previous_balance = 0
        else:
            # Get second-to-last balance (before current transaction)
            previous_balance = result.rows[1]['balance_after']
        
        # Check if any milestone was crossed
        for threshold in self.MILESTONE_THRESHOLDS:
            if previous_balance < threshold <= new_balance:
                # Milestone reached! Get milestone details
                milestone_query = """
                    SELECT milestone_id, points_threshold, reward_type, description
                    FROM milestones
                    WHERE points_threshold = %(threshold)s
                """
                
                milestone_result = self.db_manager.execute_query(
                    milestone_query,
                    {'threshold': threshold}
                )
                
                if milestone_result.rows:
                    row = milestone_result.rows[0]
                    return Milestone(
                        milestone_id=str(row['milestone_id']),
                        points_threshold=row['points_threshold'],
                        reward_type=row['reward_type'],
                        description=row['description']
                    )
        
        return None
    
    def get_milestone_progress(self, user_id: str) -> MilestoneProgress:
        """
        Get progress toward next milestone.
        
        Args:
            user_id: User UUID
            
        Returns:
            MilestoneProgress object with current progress and achieved milestones
        """
        # Get current balance
        current_points = self.get_user_balance(user_id)
        
        # Get achieved milestones
        achieved_query = """
            SELECT m.milestone_id, m.points_threshold, m.reward_type, m.description
            FROM user_milestones um
            JOIN milestones m ON um.milestone_id = m.milestone_id
            WHERE um.user_id = %(user_id)s
            ORDER BY m.points_threshold
        """
        
        achieved_result = self.db_manager.execute_query(
            achieved_query,
            {'user_id': user_id}
        )
        
        achieved_milestones = [
            Milestone(
                milestone_id=str(row['milestone_id']),
                points_threshold=row['points_threshold'],
                reward_type=row['reward_type'],
                description=row['description']
            )
            for row in achieved_result.rows
        ]
        
        # Find next milestone
        next_milestone = None
        for threshold in sorted(self.MILESTONE_THRESHOLDS):
            if current_points < threshold:
                next_milestone = threshold
                break
        
        if next_milestone is None:
            # All milestones achieved
            next_milestone = self.MILESTONE_THRESHOLDS[-1]
            points_needed = 0
            progress_percentage = 100.0
        else:
            points_needed = next_milestone - current_points
            
            # Calculate progress percentage from last milestone
            previous_milestone = 0
            for threshold in sorted(self.MILESTONE_THRESHOLDS):
                if threshold < next_milestone:
                    previous_milestone = threshold
            
            milestone_range = next_milestone - previous_milestone
            points_from_last = current_points - previous_milestone
            progress_percentage = (points_from_last / milestone_range * 100.0) if milestone_range > 0 else 0.0
        
        return MilestoneProgress(
            current_points=current_points,
            next_milestone=next_milestone,
            points_needed=points_needed,
            progress_percentage=round(progress_percentage, 2),
            achieved_milestones=achieved_milestones
        )
    
    # Private helper methods
    
    def _get_balance_in_transaction(self, transaction, user_id: str) -> int:
        """Get current balance within a transaction context."""
        query = """
            SELECT COALESCE(SUM(points_awarded), 0) as balance
            FROM points_transactions
            WHERE user_id = %(user_id)s
        """
        
        result = transaction.execute(query, {'user_id': user_id})
        return result.rows[0]['balance'] if result.rows else 0
    
    def _check_milestone_in_transaction(
        self,
        transaction,
        user_id: str,
        previous_balance: int,
        new_balance: int
    ) -> Optional[Milestone]:
        """
        Check and record milestone achievement within transaction.
        
        Args:
            transaction: Active database transaction
            user_id: User UUID
            previous_balance: Balance before this transaction
            new_balance: Balance after this transaction
            
        Returns:
            Milestone object if milestone was reached, None otherwise
        """
        # Check if any milestone was crossed
        for threshold in self.MILESTONE_THRESHOLDS:
            if previous_balance < threshold <= new_balance:
                # Milestone reached! Get milestone details
                milestone_query = """
                    SELECT milestone_id, points_threshold, reward_type, description
                    FROM milestones
                    WHERE points_threshold = %(threshold)s
                """
                
                milestone_result = transaction.execute(
                    milestone_query,
                    {'threshold': threshold}
                )
                
                if not milestone_result.rows:
                    continue
                
                row = milestone_result.rows[0]
                milestone_id = row['milestone_id']
                
                # Record milestone achievement (ignore if already exists)
                achievement_query = """
                    INSERT INTO user_milestones (user_id, milestone_id)
                    VALUES (%(user_id)s, %(milestone_id)s)
                    ON CONFLICT (user_id, milestone_id) DO NOTHING
                """
                
                transaction.execute(
                    achievement_query,
                    {
                        'user_id': user_id,
                        'milestone_id': milestone_id
                    }
                )
                
                return Milestone(
                    milestone_id=str(milestone_id),
                    points_threshold=row['points_threshold'],
                    reward_type=row['reward_type'],
                    description=row['description']
                )
        
        return None
