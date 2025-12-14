from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_ai import RLAction
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_ai import RLActionResponse, RLStateRequest
from app.services.rl_service import RLService

router = APIRouter()


@router.post("/recommend", response_model=RLActionResponse)
def get_rl_recommendation(
    state_request: RLStateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get RL agent recommendation for traffic signal control."""
    try:
        recommendation = RLService.get_recommended_action(state_request, db)
        if not recommendation:
            raise HTTPException(status_code=500, detail="Failed to generate recommendation")
        return recommendation
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RL recommendation error: {str(e)}")


@router.get("/intersection/{intersection_id}/state")
def get_current_state(
    intersection_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get current traffic state for an intersection."""
    try:
        state = RLService.get_current_traffic_state(intersection_id, db)
        return {
            "intersection_id": str(intersection_id),
            "current_state": state,
            "timestamp": state.get("timestamp")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting state: {str(e)}")


@router.patch("/action/{action_id}/apply")
def apply_rl_action(
    action_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Apply an RL recommended action."""
    action = RLService.apply_action(action_id, current_user.user_id, db)
    if not action:
        raise HTTPException(status_code=404, detail="RL action not found")
    
    return {
        "action_id": str(action_id),
        "status": "Applied",
        "applied_by": str(current_user.user_id),
        "applied_at": action.applied_at.isoformat() if action.applied_at else None,
        "message": "RL action applied successfully"
    }


@router.patch("/action/{action_id}/reject")
def reject_rl_action(
    action_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Reject an RL recommended action."""
    action = RLService.reject_action(action_id, current_user.user_id, db)
    if not action:
        raise HTTPException(status_code=404, detail="RL action not found")
    
    return {
        "action_id": str(action_id),
        "status": "Rejected",
        "rejected_by": str(current_user.user_id),
        "message": "RL action rejected"
    }


@router.patch("/action/{action_id}/reward")
def provide_action_reward(
    action_id: UUID,
    reward: float = Query(..., ge=-5.0, le=5.0, description="Reward value between -5 and 5"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Provide reward feedback for an RL action."""
    # Get current state for next_state_data
    action = db.query(RLAction).filter(RLAction.action_id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="RL action not found")
    
    current_state = RLService.get_current_traffic_state(action.intersection_id, db)
    
    updated_action = RLService.provide_reward(action_id, reward, current_state, db)
    if not updated_action:
        raise HTTPException(status_code=404, detail="Failed to update action with reward")
    
    return {
        "action_id": str(action_id),
        "reward": reward,
        "message": "Reward provided successfully"
    }


@router.get("/intersection/{intersection_id}/actions", response_model=List[dict])
def get_intersection_rl_actions(
    intersection_id: UUID,
    limit: int = Query(50, ge=1, le=500),
    applied_only: bool = Query(False, description="Show only applied actions"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get recent RL actions for an intersection."""
    query = db.query(RLAction).filter(RLAction.intersection_id == intersection_id)
    
    if applied_only:
        query = query.filter(RLAction.applied == "Applied")
    
    actions = (
        query.order_by(RLAction.created_at.desc())
        .limit(limit)
        .all()
    )
    
    return [
        {
            "action_id": str(action.action_id),
            "model_id": str(action.model_id),
            "recommended_action": action.recommended_action,
            "action_value": action.action_value,
            "confidence_score": action.confidence_score,
            "applied": action.applied,
            "created_at": action.created_at.isoformat(),
            "applied_at": action.applied_at.isoformat() if action.applied_at else None,
            "reward": action.reward,
            "state_data": action.state_data
        }
        for action in actions
    ]


@router.get("/action/{action_id}")
def get_rl_action_details(
    action_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get detailed information about a specific RL action."""
    action = db.query(RLAction).filter(RLAction.action_id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="RL action not found")
    
    return {
        "action_id": str(action.action_id),
        "model_id": str(action.model_id),
        "intersection_id": str(action.intersection_id),
        "recommended_action": action.recommended_action,
        "action_value": action.action_value,
        "confidence_score": action.confidence_score,
        "applied": action.applied,
        "created_at": action.created_at.isoformat(),
        "applied_at": action.applied_at.isoformat() if action.applied_at else None,
        "reward": action.reward,
        "state_data": action.state_data,
        "next_state_data": action.next_state_data
    }


@router.post("/intersection/{intersection_id}/auto-recommend")
def auto_recommend_for_intersection(
    intersection_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Automatically generate RL recommendation based on current intersection state."""
    try:
        # Get current state
        current_state = RLService.get_current_traffic_state(intersection_id, db)
        
        # Create state request
        state_request = RLStateRequest(
            intersection_id=intersection_id,
            current_phase=current_state.get("current_phase", "NS_Green"),
            vehicle_counts=current_state.get("vehicle_counts", {"inbound": 0, "outbound": 0}),
            queue_lengths=current_state.get("queue_lengths"),
            waiting_times=current_state.get("waiting_times")
        )
        
        # Get recommendation
        recommendation = RLService.get_recommended_action(state_request, db)
        
        return {
            "intersection_id": str(intersection_id),
            "current_state": current_state,
            "recommendation": {
                "action_id": str(recommendation.action_id),
                "recommended_action": recommendation.recommended_action,
                "confidence_score": recommendation.confidence_score,
                "reasoning": recommendation.reasoning
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Auto-recommendation error: {str(e)}")


@router.get("/model/{model_id}/performance")
def get_rl_model_performance(
    model_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get performance statistics for an RL model."""
    try:
        stats = RLService.get_model_performance_stats(model_id, db)
        return {
            "model_id": str(model_id),
            "performance_statistics": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting performance stats: {str(e)}")
