from datetime import datetime
from typing import Dict, Optional
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.db.models_ai import AIModel
from app.db.models_network import Camera, Intersection
from app.schemas_ai import CVProcessingRequest, CVProcessingResponse
from app.services.model_service import ModelService


class CVService:
    """Service for Computer Vision processing of traffic camera feeds."""

    @classmethod
    def process_camera_feed(
        cls, request: CVProcessingRequest, db: Session
    ) -> Optional[CVProcessingResponse]:
        """Process camera image to detect vehicles and assess traffic conditions."""
        
        # Validate camera and intersection exist
        camera = db.query(Camera).filter(Camera.camera_id == request.camera_id).first()
        if not camera:
            raise ValueError("Camera not found")

        intersection = db.query(Intersection).filter(
            Intersection.intersection_id == request.intersection_id
        ).first()
        if not intersection:
            raise ValueError("Intersection not found")

        # Get active CV model
        model_record = ModelService.get_active_model("cv", db)
        if not model_record:
            raise ValueError("No active CV model available")

        # Load the CV model
        cv_model = ModelService.load_model(model_record.model_id, db)
        if not cv_model:
            raise ValueError("Failed to load CV model")

        # Process the image (mock implementation)
        processing_result = cv_model.process_image(request.image_data)

        # Create response
        response = CVProcessingResponse(
            processing_id=uuid4(),
            camera_id=request.camera_id,
            intersection_id=request.intersection_id,
            detected_vehicles=processing_result["detected_vehicles"],
            vehicle_types=processing_result["vehicle_types"],
            congestion_level=processing_result["congestion_level"],
            confidence_scores=processing_result["confidence_scores"],
            processing_time_ms=processing_result["processing_time_ms"],
            timestamp=request.timestamp or datetime.utcnow()
        )

        return response

    @classmethod
    def batch_process_intersection_cameras(
        cls, intersection_id: UUID, db: Session
    ) -> Dict[str, CVProcessingResponse]:
        """Process all camera feeds for an intersection."""
        # Get all cameras for the intersection
        cameras = db.query(Camera).filter(
            Camera.intersection_id == intersection_id,
            Camera.status == "Active"
        ).all()

        results = {}
        for camera in cameras:
            try:
                request = CVProcessingRequest(
                    camera_id=camera.camera_id,
                    intersection_id=intersection_id,
                    timestamp=datetime.utcnow()
                )
                result = cls.process_camera_feed(request, db)
                if result:
                    results[str(camera.camera_id)] = result
            except Exception as e:
                print(f"Failed to process camera {camera.camera_id}: {e}")
                continue

        return results

    @classmethod
    def get_aggregated_intersection_data(
        cls, intersection_id: UUID, db: Session
    ) -> Dict:
        """Get aggregated CV data for all cameras at an intersection."""
        camera_results = cls.batch_process_intersection_cameras(intersection_id, db)
        
        if not camera_results:
            return {
                "intersection_id": str(intersection_id),
                "total_detected_vehicles": 0,
                "vehicle_types": {"car": 0, "truck": 0, "motorcycle": 0},
                "overall_congestion_level": "Low",
                "camera_count": 0,
                "average_confidence": 0.0,
                "timestamp": datetime.utcnow().isoformat()
            }

        # Aggregate results from all cameras
        total_vehicles = sum(result.detected_vehicles for result in camera_results.values())
        
        # Combine vehicle types
        aggregated_types = {"car": 0, "truck": 0, "motorcycle": 0}
        for result in camera_results.values():
            for vehicle_type, count in result.vehicle_types.items():
                if vehicle_type in aggregated_types:
                    aggregated_types[vehicle_type] += count

        # Determine overall congestion level
        congestion_levels = [result.congestion_level for result in camera_results.values()]
        congestion_scores = {"Low": 1, "Moderate": 2, "High": 3, "Severe": 4}
        avg_congestion_score = sum(congestion_scores.get(level, 1) for level in congestion_levels) / len(congestion_levels)
        
        if avg_congestion_score < 1.5:
            overall_congestion = "Low"
        elif avg_congestion_score < 2.5:
            overall_congestion = "Moderate"
        elif avg_congestion_score < 3.5:
            overall_congestion = "High"
        else:
            overall_congestion = "Severe"

        # Calculate average confidence
        all_confidences = []
        for result in camera_results.values():
            all_confidences.extend(result.confidence_scores.values())
        avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0.0

        return {
            "intersection_id": str(intersection_id),
            "total_detected_vehicles": total_vehicles,
            "vehicle_types": aggregated_types,
            "overall_congestion_level": overall_congestion,
            "camera_count": len(camera_results),
            "average_confidence": round(avg_confidence, 3),
            "individual_cameras": {
                camera_id: {
                    "detected_vehicles": result.detected_vehicles,
                    "congestion_level": result.congestion_level,
                    "processing_time_ms": result.processing_time_ms
                }
                for camera_id, result in camera_results.items()
            },
            "timestamp": datetime.utcnow().isoformat()
        }

    @classmethod
    def simulate_real_time_processing(
        cls, intersection_id: UUID, duration_minutes: int, db: Session
    ) -> Dict:
        """Simulate real-time CV processing for testing purposes."""
        # Validate intersection exists
        intersection = db.query(Intersection).filter(
            Intersection.intersection_id == intersection_id
        ).first()
        if not intersection:
            raise ValueError("Intersection not found")

        # Get cameras for this intersection
        cameras = db.query(Camera).filter(
            Camera.intersection_id == intersection_id,
            Camera.status == "Active"
        ).all()

        if not cameras:
            raise ValueError("No active cameras found for intersection")

        # Simulate processing over time
        processing_results = []
        import random
        from datetime import timedelta

        start_time = datetime.utcnow()
        current_time = start_time
        end_time = start_time + timedelta(minutes=duration_minutes)

        while current_time <= end_time:
            for camera in cameras:
                # Simulate processing for each camera
                request = CVProcessingRequest(
                    camera_id=camera.camera_id,
                    intersection_id=intersection_id,
                    timestamp=current_time
                )
                
                try:
                    result = cls.process_camera_feed(request, db)
                    if result:
                        processing_results.append({
                            "timestamp": current_time.isoformat(),
                            "camera_id": str(camera.camera_id),
                            "detected_vehicles": result.detected_vehicles,
                            "congestion_level": result.congestion_level,
                            "processing_time_ms": result.processing_time_ms
                        })
                except Exception as e:
                    print(f"Simulation error for camera {camera.camera_id}: {e}")

            # Move to next time interval (every 30 seconds)
            current_time += timedelta(seconds=30)

        return {
            "intersection_id": str(intersection_id),
            "simulation_duration_minutes": duration_minutes,
            "total_processing_events": len(processing_results),
            "cameras_processed": len(cameras),
            "processing_results": processing_results[-20:],  # Last 20 results
            "summary": {
                "avg_vehicles_detected": sum(r["detected_vehicles"] for r in processing_results) / len(processing_results) if processing_results else 0,
                "avg_processing_time_ms": sum(r["processing_time_ms"] for r in processing_results) / len(processing_results) if processing_results else 0,
                "congestion_distribution": {
                    level: len([r for r in processing_results if r["congestion_level"] == level])
                    for level in ["Low", "Moderate", "High", "Severe"]
                }
            }
        }
