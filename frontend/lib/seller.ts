import type { Report } from '@/types';
import { formatINR } from './utils.ts';

/** The message to the seller in Hindi. Worded so it fits a buyer of any gender. */
export function hindiMessage({ rto_data: rto, price_data: price, vehicle_number: number }: Report) {
  const car = rto ? `${rto.year ?? ''} ${rto.make} ${rto.model}`.trim() : 'गाड़ी';
  const lines = [`नमस्ते, मुझे आपकी ${car} (${number}) में दिलचस्पी है।`];
  if (rto?.hypothecation) lines.push('रिकॉर्ड में गाड़ी पर लोन दिख रहा है। कृपया बैंक की NOC और साइन किया हुआ फ़ॉर्म 35 तैयार रखें।');
  if (rto?.challan_count) {
    const amount = rto.challan_amount ? ` (${formatINR(rto.challan_amount)})` : '';
    lines.push(`रिकॉर्ड में ${rto.challan_count} चालान${amount} दिख रहे हैं। कृपया ट्रांसफ़र से पहले इन्हें भर दें या रसीद दिखा दें।`);
  }
  if (price) {
    const asking = price.asking_price_inr;
    if (asking && asking > price.fair_price_inr) {
      lines.push(`इस मॉडल और साल के हिसाब से सही कीमत लगभग ${formatINR(price.fair_price_inr)} है। आपकी कीमत ${formatINR(asking)} इससे ज़्यादा है।`);
    }
    // Never offer more than the seller asks for
    lines.push(`मेरा ऑफ़र ${formatINR(Math.min(price.fair_price_inr, asking ?? Infinity))} है। ठीक लगे तो बताइए।`);
  }
  return [...lines, 'धन्यवाद!'].join('\n\n');
}
