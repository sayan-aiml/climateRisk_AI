"""
ClimateRisk AI - Portfolio API Endpoints
Advanced portfolio management and scenario analysis
"""

from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
import logging
from app.core.database import get_db
from app.schemas.schemas import (
    PortfolioCreate, 
    PortfolioResponse,
    PortfolioRiskRequest
)
from app.services.portfolio_analysis import PortfolioManager, ScenarioAnalyzer
from app.services.advanced_risk_models import AdvancedFloodRiskModel

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/portfolios", tags=["Portfolio Management"])

# Initialize services
portfolio_manager = PortfolioManager()
scenario_analyzer = ScenarioAnalyzer(portfolio_manager)

@router.post("/", response_model=Dict[str, Any])
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """Create a new risk portfolio"""
    try:
        # Convert locations to proper format
        locations = []
        for location_id in portfolio_data.locations:
            # In production, fetch location details from database
            # For demo, create mock location data
            location = {
                'id': str(location_id),
                'name': f"Location {str(location_id)[:8]}",
                'latitude': 12.9716,  # Default Bangalore coordinates
                'longitude': 77.5946,
                'value': portfolio_data.location_values.get(str(location_id), 1000000) if portfolio_data.location_values else 1000000,
                'area_sqm': 1000,
                'building_density': 0.6,
                'green_cover_percent': 30
            }
            locations.append(location)
        
        # Create portfolio
        portfolio = portfolio_manager.create_portfolio(
            name=portfolio_data.portfolio_name,
            user_id=user_id,
            locations=locations
        )
        
        return {
            "success": True,
            "message": "Portfolio created successfully",
            "data": portfolio
        }
        
    except Exception as e:
        logger.error(f"Error creating portfolio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating portfolio: {str(e)}"
        )

@router.get("/{portfolio_id}", response_model=Dict[str, Any])
async def get_portfolio(
    portfolio_id: str,
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """Get portfolio details"""
    try:
        portfolio = portfolio_manager.get_portfolio(portfolio_id)
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        # In production, verify user ownership
        if portfolio['user_id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        return {
            "success": True,
            "data": portfolio
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving portfolio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving portfolio: {str(e)}"
        )

@router.get("/", response_model=Dict[str, Any])
async def list_portfolios(
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """List all portfolios for user"""
    try:
        portfolios = portfolio_manager.list_portfolios(user_id)
        
        return {
            "success": True,
            "data": {
                "portfolios": portfolios,
                "count": len(portfolios)
            }
        }
        
    except Exception as e:
        logger.error(f"Error listing portfolios: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing portfolios: {str(e)}"
        )

@router.post("/{portfolio_id}/scenario-analysis", response_model=Dict[str, Any])
async def analyze_portfolio_scenario(
    portfolio_id: str,
    request: PortfolioRiskRequest = Body(...),
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """Analyze portfolio under different climate scenarios"""
    try:
        # Verify portfolio exists and user has access
        portfolio = portfolio_manager.get_portfolio(portfolio_id)
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        if portfolio['user_id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Perform scenario analysis
        scenario_analysis = scenario_analyzer.analyze_scenario(
            portfolio_id=portfolio_id,
            scenario=request.scenario_type
        )
        
        return {
            "success": True,
            "message": f"Scenario analysis completed for {request.scenario_type} scenario",
            "data": scenario_analysis
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing scenario analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error performing scenario analysis: {str(e)}"
        )

@router.delete("/{portfolio_id}", response_model=Dict[str, Any])
async def delete_portfolio(
    portfolio_id: str,
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """Delete a portfolio"""
    try:
        # Verify portfolio exists and user has access
        portfolio = portfolio_manager.get_portfolio(portfolio_id)
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        if portfolio['user_id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Delete portfolio
        success = portfolio_manager.delete_portfolio(portfolio_id)
        
        if success:
            return {
                "success": True,
                "message": "Portfolio deleted successfully"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete portfolio"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting portfolio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting portfolio: {str(e)}"
        )

@router.post("/bulk-risk-assessment", response_model=Dict[str, Any])
async def bulk_risk_assessment(
    locations: List[Dict[str, Any]],
    user_id: str = "demo_user",  # In production, get from auth
    db: Session = Depends(get_db)
):
    """Perform bulk risk assessment for multiple locations"""
    try:
        results = []
        failed_assessments = []
        
        for location in locations:
            try:
                # Validate required fields
                required_fields = ['latitude', 'longitude']
                for field in required_fields:
                    if field not in location:
                        raise ValueError(f"Missing required field: {field}")
                
                # Perform risk assessment
                analysis = portfolio_manager._analyze_location(location)
                results.append(analysis)
                
            except Exception as e:
                failed_assessments.append({
                    'location': location.get('name', 'Unknown'),
                    'error': str(e)
                })
        
        # Calculate summary statistics
        successful_analyses = [r for r in results if 'error' not in r]
        if successful_analyses:
            avg_flood_risk = np.mean([r['flood_risk']['risk_score'] for r in successful_analyses])
            avg_heat_risk = np.mean([r['heat_risk']['heat_risk_score'] for r in successful_analyses])
            risk_categories = [r['risk_category'] for r in successful_analyses]
            risk_distribution = {cat: risk_categories.count(cat) for cat in set(risk_categories)}
        else:
            avg_flood_risk = avg_heat_risk = 0
            risk_distribution = {}
        
        return {
            "success": True,
            "message": f"Assessment completed for {len(results)} locations",
            "data": {
                "results": results,
                "summary": {
                    "total_locations": len(locations),
                    "successful_assessments": len(successful_analyses),
                    "failed_assessments": len(failed_assessments),
                    "average_flood_risk": round(avg_flood_risk, 4),
                    "average_heat_risk": round(avg_heat_risk, 4),
                    "risk_distribution": risk_distribution
                },
                "failed": failed_assessments
            }
        }
        
    except Exception as e:
        logger.error(f"Error performing bulk risk assessment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error performing bulk risk assessment: {str(e)}"
        )

# Add to main router imports
"""
To use these endpoints, add the following to your main.py:

from app.api.v1 import portfolios

app.include_router(portfolios.router)
"""