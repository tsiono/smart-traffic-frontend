from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models_ai import AIModel, RLAction
from app.db.models_network import Intersection, TrafficDataAggregated
from app.schemas_ai import RLActionResponse, RLStateRequest
from app.services.model_service import ModelService


class RLService:
    """Service for Reinforcement Learning traffic signal control."""

    @classmethod
    def get_recommended_action(
        cls, state_request: RLStateRequest, db: Session
    ) -> Optional[RLActionResponse]:
        """Get RL agent recommendation for traffic signal control."""
        
        # Validate intersection exists
        intersection = db.query(Intersection).filter(
            Intersection.intersection_id == state_request.intersection_id
        ).first()
        if not intersection:
            raise ValueError("Intersection not found")

        # Get active RL model
        model_record = ModelService.get_active_model("rl", db)
        if not model_record:
            raise ValueError("No active RL model available")

        # Load the RL model
        rl_model = ModelService.load_model(model_record.model_id, db)
        if not rl_model:
            raise ValueError("Failed to load RL model")

        # Prepare state data
        state_data = {
            "current_phase": state_request.current_phase,
            "vehicle_counts": state_request.vehicle_counts,
            "queue_lengths": state_request.queue_lengths or {},
            "waiting_times": state_request.waiting_times or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        # Get recommendation from RL model
        recommendation = rl_model.get_recommended_action(state_data)

        # Store the action in database for logging
        rl_action = RLAction(
            model_id=model_record.model_id,
            intersection_id=state_request.intersection_id,
            state_data=state_data,
            recommended_action=recommendation["recommended_action"],
            action_value=recommendation.get("action_value"),
            confidence_score=recommendation.get("confidence_score"),
            applied="Recommended"
        )

        db.add(rl_action)
        db.commit()
        db.refresh(rl_action)

        return RLActionResponse(
            action_id=rl_action.action_id,
            model_id=model_record.model_id,
            intersection_id=state_request.intersection_id,
            recommended_action=recommendation["recommended_action"],
            action_value=recommendation.get("action_value"),
            confidence_score=recommendation.get("confidence_score"),
            reasoning=recommendation.get("reasoning"),
            created_at=rl_action.created_at
        )

    @classmethod
    def apply_action(
        cls, action_id: UUID, applied_by: UUID, db: Session
    ) -> Optional[RLAction]:
        """Mark an RL action as applied."""
        action = db.query(RLAction).filter(RLAction.action_id == action_id).first()
        if not action:
            return None

        action.applied = "Applied"
        action.applied_at = datetime.utcnow()
        db.commit()
        db.refresh(action)
        return action

    @classmethod
    def reject_action(
        cls, action_id: UUID, rejected_by: UUID, db: Session
    ) -> Optional[RLAction]:
        """Mark an RL action as rejected."""
        action = db.query(RLAction).filter(RLAction.action_id == action_id).first()
        if not action:
            return None

        action.applied = "Rejected"
        db.commit()
        db.refresh(action)
        return action

    @classmethod
    def provide_reward(
        cls, action_id: UUID, reward: float, next_state: Dict, db: Session
    ) -> Optional[RLAction]:
        """Provide reward feedback for an RL action."""
        action = db.query(RLAction).filter(RLAction.action_id == action_id).first()
        if not action:
            return None

        action.reward = reward
        action.next_state_data = next_state
        db.commit()
        db.refresh(action)
        return action

    @classmethod
    def get_current_traffic_state(
        cls, intersection_id: UUID, db: Session
    ) -> Dict:
        """Get current traffic state for an intersection."""
        # Get latest traffic data
        latest_data = (
            db.query(TrafficDataAggregated)
            .filter(TrafficDataAggregated.intersection_id == intersection_id)
            .order_by(TrafficDataAggregated.timestamp.desc())
            .first()
        )

        if not latest_data:
            return {
                "current_phase": "NS_Green",
                "vehicle_counts": {"inbound": 0, "outbound": 0},
                "queue_lengths": {"inbound": 0, "outbound": 0},
                "waiting_times": {"inbound": 0.0, "outbound": 0.0},
                "congestion_level": "Low",
                "timestamp": datetime.utcnow().isoformat()
            }

        return {
            "current_phase": latest_data.current_signal_phase or "NS_Green",
            "vehicle_counts": {
                "inbound": latest_data.vehicle_count_inbound or 0,
                "outbound": latest_data.vehicle_count_outbound or 0
            },
            "queue_lengths": {
                "inbound": (latest_data.vehicle_count_inbound or 0) // 3,
                "outbound": (latest_data.vehicle_count_outbound or 0) // 3
            },
            "waiting_times": {
                "inbound": max(0, (latest_data.predicted_delay_min or 0) * 0.6),
                "outbound": max(0, (latest_data.predicted_delay_min or 0) * 0.4)
            },
            "congestion_level": latest_data.congestion_level or "Low",
            "avg_speeds": {
                "inbound": latest_data.avg_speed_inbound or 0,
                "outbound": latest_data.avg_speed_outbound or 0
            },
            "timestamp": latest_data.timestamp.isoformat()
        }

    @classmethod
    def get_action_history(
        cls, intersection_id: UUID, limit: int, db: Session
    ) -> List[RLAction]:
        """Get recent RL actions for an intersection."""
        return (
            db.query(RLAction)
            .filter(RLAction.intersection_id == intersection_id)
            .order_by(RLAction.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def calculate_reward(
        cls, previous_state: Dict, action: str, current_state: Dict
    ) -> float:
        """Calculate reward for an RL action based on state transition."""
        # Simple reward function based on traffic improvement
        prev_total_vehicles = (
            previous_state.get("vehicle_counts", {}).get("inbound", 0) +
            previous_state.get("vehicle_counts", {}).get("outbound", 0)
        )
        
        curr_total_vehicles = (
            current_state.get("vehicle_counts", {}).get("inbound", 0) +
            current_state.get("vehicle_counts", {}).get("outbound", 0)
        )

        # Reward for reducing vehicle count (clearing traffic)
        vehicle_reduction_reward = (prev_total_vehicles - curr_total_vehicles) * 0.1

        # Penalty for high congestion
        congestion_penalty = 0
        curr_congestion = current_state.get("congestion_level", "Low")
        if curr_congestion == "Severe":
            congestion_penalty = -2.0
        elif curr_congestion == "High":
            congestion_penalty = -1.0
        elif curr_congestion == "Moderate":
            congestion_penalty = -0.2

        # Reward for balanced traffic flow
        inbound = current_state.get("vehicle_counts", {}).get("inbound", 0)
        outbound = current_state.get("vehicle_counts", {}).get("outbound", 0)
        if inbound > 0 and outbound > 0:
            balance_ratio = min(inbound, outbound) / max(inbound, outbound)
            balance_reward = balance_ratio * 0.5
        else:
            balance_reward = 0

        total_reward = vehicle_reduction_reward + congestion_penalty + balance_reward
        return round(max(-5.0, min(5.0, total_reward)), 2)  # Clamp between -5 and 5

    @classmethod
    def get_model_performance_stats(
        cls, model_id: UUID, db: Session
    ) -> Dict:
        """Get performance statistics for an RL model."""
        actions = db.query(RLAction).filter(
            RLAction.model_id == model_id,
            RLAction.reward.isnot(None)
        ).all()

        if not actions:
            return {
                "total_actions": 0,
                "applied_actions": 0,
                "average_reward": 0.0,
                "success_rate": 0.0
            }

        total_actions = len(actions)
        applied_actions = len([a for a in actions if a.applied == "Applied"])
        rewards = [a.reward for a in actions if a.reward is not None]
        
        avg_reward = sum(rewards) / len(rewards) if rewards else 0.0
        success_rate = len([r for r in rewards if r > 0]) / len(rewards) if rewards else 0.0

        return {
            "total_actions": total_actions,
            "applied_actions": applied_actions,
            "average_reward": round(avg_reward, 2),
            "success_rate": round(success_rate, 2),
            "reward_distribution": {
                "positive": len([r for r in rewards if r > 0]),
                "neutral": len([r for r in rewards if r == 0]),
                "negative": len([r for r in rewards if r < 0])
            }
        }
