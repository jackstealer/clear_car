"""Negotiation script generation using GPT-4o."""
import logging
from typing import Dict, Any
from openai import AsyncOpenAI
from config import settings
import json

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def generate_negotiation_script(
    vehicle_info: Dict[str, Any],
    rto_data: Dict[str, Any],
    damage_data: Dict[str, Any],
    price_data: Dict[str, Any],
    maintenance_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Generate AI-powered negotiation script using GPT-4o.
    
    Args:
        vehicle_info: Basic vehicle information
        rto_data: RTO history data
        damage_data: Damage analysis results
        price_data: Price check results
        maintenance_data: Maintenance predictions
        
    Returns:
        Dictionary containing negotiation script and recommendations
    """
    try:
        # Build context for GPT
        system_prompt = """You are ClearCar DealBot, an expert used car negotiation assistant for the Indian market. 
Write a WhatsApp message the buyer can send to the seller. Be specific with ₹ amounts. 
Polite but firm. Max 200 words. Mix English with natural Hindi phrases (like 'bhai', 'thoda', 'fair deal'). 
End with the target offer price.

Return your response as JSON with this structure:
{
    "message": "the WhatsApp message text",
    "points": ["point 1", "point 2", ...],
    "offer_price": 500000,
    "max_price": 550000
}"""

        # Build user prompt with all data
        user_prompt = _build_negotiation_prompt(
            vehicle_info, rto_data, damage_data, price_data, maintenance_data
        )
        
        # Call GPT-4o
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        # Parse response
        result_text = response.choices[0].message.content
        result = json.loads(result_text)
        
        # Calculate potential savings
        asking_price = price_data.get('asking_price_inr', 0)
        offer_price = result.get('offer_price', 0)
        potential_savings = asking_price - offer_price if asking_price else 0
        
        return {
            'whatsapp_message': result.get('message', ''),
            'negotiation_points': result.get('points', []),
            'offer_price': result.get('offer_price', 0),
            'max_price': result.get('max_price', 0),
            'potential_savings': potential_savings
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing GPT response: {e}")
        return _get_fallback_negotiation(vehicle_info, price_data)
    except Exception as e:
        logger.error(f"Error generating negotiation script: {e}")
        return _get_fallback_negotiation(vehicle_info, price_data)


def _build_negotiation_prompt(
    vehicle_info: Dict[str, Any],
    rto_data: Dict[str, Any],
    damage_data: Dict[str, Any],
    price_data: Dict[str, Any],
    maintenance_data: Dict[str, Any]
) -> str:
    """Build detailed prompt for GPT with all vehicle data."""
    
    # Extract key information
    year = vehicle_info.get('year', 'Unknown')
    make = vehicle_info.get('make', 'Unknown')
    model = vehicle_info.get('model', 'Unknown')
    
    asking_price = price_data.get('asking_price_inr', 0)
    fair_price = price_data.get('fair_price_inr', 0)
    asking_vs_market = price_data.get('asking_vs_market_pct', 0)
    
    owner_count = rto_data.get('owner_count', 'Unknown')
    hypothecation = rto_data.get('hypothecation', False)
    challan_count = rto_data.get('challan_count', 0)
    challan_amount = rto_data.get('challan_amount', 0)
    
    damage_score = damage_data.get('overall_damage_score', 0)
    repair_min = damage_data.get('total_repair_estimate_min', 0)
    repair_max = damage_data.get('total_repair_estimate_max', 0)
    total_detections = damage_data.get('total_detections', 0)
    
    total_maintenance = maintenance_data.get('total_3yr_cost', 0)
    known_faults = maintenance_data.get('known_faults', [])
    
    # Build damage list
    damage_list = []
    if total_detections > 0:
        detections_per_photo = damage_data.get('detections_per_photo', [])
        for photo_detections in detections_per_photo:
            for detection in photo_detections:
                damage_list.append(
                    f"{detection['class_name']} ({detection['severity']}) - "
                    f"₹{detection['repair_cost_min']:,} to ₹{detection['repair_cost_max']:,}"
                )
    
    # Build known faults list
    faults_list = []
    for fault in known_faults[:3]:  # Top 3 faults
        faults_list.append(
            f"{fault['description']} (₹{fault['avg_fix_cost_inr']:,})"
        )
    
    prompt = f"""Vehicle: {year} {make} {model}
Asking price: ₹{asking_price:,}
ClearCar fair price: ₹{fair_price:,}
Market position: asking is {abs(asking_vs_market):.1f}% {'above' if asking_vs_market > 0 else 'below'} market median

Owner count: {owner_count}
Hypothecation: {'Yes (loan pending)' if hypothecation else 'No'}
Pending challans: ₹{challan_amount:,} ({challan_count} challans)

Damage found: {len(damage_list)} issues detected
{chr(10).join(damage_list) if damage_list else 'No major damage detected'}
Total repair estimate: ₹{repair_min:,} to ₹{repair_max:,}

Known issues for this model:
{chr(10).join(faults_list) if faults_list else 'No major known issues'}

3-year maintenance estimate: ₹{total_maintenance:,}

Generate:
1. WhatsApp negotiation message (mix English and Hindi, friendly but firm)
2. List of 3-5 specific negotiation points with ₹ amounts
3. Recommended offer price (be realistic)
4. Maximum price buyer should pay"""

    return prompt


def _get_fallback_negotiation(
    vehicle_info: Dict[str, Any],
    price_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Fallback negotiation when GPT fails."""
    asking_price = price_data.get('asking_price_inr', 0)
    fair_price = price_data.get('fair_price_inr', 0)
    
    # Calculate offer (10-15% below asking)
    offer_price = int(asking_price * 0.85) if asking_price else int(fair_price * 0.95)
    max_price = int(asking_price * 0.92) if asking_price else fair_price
    
    year = vehicle_info.get('year', '')
    make = vehicle_info.get('make', '')
    model = vehicle_info.get('model', '')
    
    message = f"""Hi, I'm interested in your {year} {make} {model}. 

I've done a detailed check and found the market price is around ₹{fair_price:,}. Your asking price seems a bit high considering the vehicle's condition and history.

I'd like to offer ₹{offer_price:,} for a quick deal. This is a fair price based on current market rates. Let me know if we can work this out.

Thanks!"""

    return {
        'whatsapp_message': message,
        'negotiation_points': [
            f"Market fair price is ₹{fair_price:,}",
            f"Offering ₹{offer_price:,} for quick closure",
            "Ready with immediate payment"
        ],
        'offer_price': offer_price,
        'max_price': max_price,
        'potential_savings': asking_price - offer_price if asking_price else 0
    }
