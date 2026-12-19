"""Negotiation script generation using OpenAI."""
import re
import logging
from typing import Dict, Any, Optional
from openai import AsyncOpenAI
from config import is_configured, settings
import json

logger = logging.getLogger(__name__)

def _inr(amount: int) -> str:
    """Indian digit grouping: 247320 -> 2,47,320."""
    head, tail = divmod(int(amount), 1000)
    if not head:
        return str(tail)
    return re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", str(head)) + f",{tail:03d}"


async def generate_negotiation_script(
    rto_data: Dict[str, Any],
    damage_data: Dict[str, Any],
    price_data: Dict[str, Any],
    maintenance_data: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    Generate AI-powered negotiation script using OpenAI.
    
    Args:
        rto_data: RTO history data
        damage_data: Damage analysis results
        price_data: Price check results
        maintenance_data: Maintenance predictions
        
    Returns:
        Negotiation script and recommendations, or None when there is no price to argue from
    """
    if not price_data:
        return None
    if not is_configured(settings.OPENAI_API_KEY):
        return _get_fallback_negotiation(rto_data, price_data)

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
            rto_data, damage_data, price_data, maintenance_data
        )
        
        # One client per call: each report runs in its own event loop
        async with AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=45) as client:
            response = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
        
        # Parse response
        result_text = response.choices[0].message.content
        result = json.loads(result_text)
        
        # Calculate potential savings
        asking_price = price_data.get('asking_price_inr') or 0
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
        return _get_fallback_negotiation(rto_data, price_data)
    except Exception as e:
        logger.error(f"Error generating negotiation script: {e}")
        return _get_fallback_negotiation(rto_data, price_data)


def _build_negotiation_prompt(
    rto_data: Dict[str, Any],
    damage_data: Dict[str, Any],
    price_data: Dict[str, Any],
    maintenance_data: Dict[str, Any]
) -> str:
    """Build detailed prompt for GPT with all vehicle data."""
    
    # Extract key information
    year = rto_data.get('year') or 'Unknown'
    make = rto_data.get('make', 'Unknown')
    model = rto_data.get('model', 'Unknown')
    
    asking_price = price_data.get('asking_price_inr') or 0
    fair_price = price_data.get('fair_price_inr', 0)
    asking_vs_market = price_data.get('asking_vs_market_pct')
    
    owner_count = rto_data.get('owner_count') or 'Unknown'
    hypothecation = {True: 'Yes (loan pending)', False: 'No'}.get(rto_data.get('hypothecation'), 'Unknown')
    challan_count = rto_data.get('challan_count')
    challans = 'Unknown' if challan_count is None else f"₹{rto_data.get('challan_amount') or 0:,} ({challan_count} challans)"
    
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
                    f"{detection['class_name']} {detection.get('location', '')} ({detection['severity']}) - "
                    f"₹{detection['repair_cost_min']:,} to ₹{detection['repair_cost_max']:,}"
                )
    
    if damage_list:
        damage = '\n'.join(damage_list)
    elif damage_data and not damage_data.get('unavailable'):
        damage = 'No damage detected in photos'
    else:
        damage = 'Not inspected: do not claim the car is damaged or undamaged'

    if asking_vs_market is None:
        asking = 'not known: do not state one'
    else:
        side = 'above' if asking_vs_market > 0 else 'below'
        asking = f"₹{asking_price:,}, {abs(asking_vs_market):.1f}% {side} the fair price"

    # Build known faults list
    faults_list = []
    for fault in known_faults[:3]:  # Top 3 faults
        faults_list.append(
            f"{fault['description']} (₹{fault['avg_fix_cost_inr']:,})"
        )
    
    prompt = f"""Vehicle: {year} {make} {model}
Asking price: {asking}
ClearCar fair price: ₹{fair_price:,}

Owner count: {owner_count}
Hypothecation: {hypothecation}
Pending challans: {challans}

Damage found:
{damage}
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
    rto_data: Dict[str, Any],
    price_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Fallback negotiation when GPT fails."""
    asking_price = price_data.get('asking_price_inr') or 0
    fair_price = price_data.get('fair_price_inr', 0)
    
    # Open 15% below asking, but never above the fair price
    offer_price = min(int(asking_price * 0.85), fair_price) if asking_price else int(fair_price * 0.95)
    max_price = min(int(asking_price * 0.92), fair_price) if asking_price else fair_price
    
    year = rto_data.get('year', '')
    make = rto_data.get('make', '')
    model = rto_data.get('model', '')
    
    too_high = " Your asking price is above that." if asking_price > fair_price else ""

    # The same two record problems the Hindi message in the frontend raises
    records = ""
    if rto_data.get('hypothecation'):
        records += "The records show a loan on the car. Please keep the bank's NOC and a signed Form 35 ready.\n\n"
    challans = rto_data.get('challan_count')
    if challans:
        amount = f" worth ₹{_inr(rto_data['challan_amount'])}" if rto_data.get('challan_amount') else ""
        records += (
            f"The records show {challans} pending challan{'s' if challans > 1 else ''}{amount}. "
            "Please pay before the transfer, or show me the receipt.\n\n"
        )

    message = f"""Hi, I'm interested in your {year} {make} {model}.

{records}I've checked prices for this model and age, and a fair price is around ₹{_inr(fair_price)}.{too_high}

I'd like to offer ₹{_inr(offer_price)} for a quick deal. Let me know if we can work this out.

Thanks!"""

    return {
        'whatsapp_message': message,
        'negotiation_points': [
            f"Market fair price is ₹{_inr(fair_price)}",
            f"Offering ₹{_inr(offer_price)} for quick closure",
            "Ready with immediate payment"
        ],
        'offer_price': offer_price,
        'max_price': max_price,
        'potential_savings': asking_price - offer_price if asking_price else 0
    }
