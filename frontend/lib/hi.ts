/** Hindi text, keyed by the English it replaces. Car and RTO words stay as buyers say them. */
export const hi: Record<string, string> = {
  'The car is blacklisted. The seller has to clear this with the RTO first.':
    'गाड़ी ब्लैकलिस्ट में है। बेचने वाले को पहले RTO से इसे हटवाना होगा।',
  "A loan is still open on the car. Get the lender's no objection certificate and signed Form 35.":
    'गाड़ी पर लोन बाकी है। बैंक की NOC और साइन किया हुआ फ़ॉर्म 35 लें।',
  '1 challan worth {amount} on record. Ask the seller to pay it, or show the receipt, before the transfer.':
    'रिकॉर्ड में 1 चालान है, रकम {amount}। ट्रांसफ़र से पहले बेचने वाला इसे भरे या रसीद दिखाए।',
  '{count} challans worth {amount} on record. Ask the seller to pay them, or show the receipts, before the transfer.':
    'रिकॉर्ड में {count} चालान हैं, रकम {amount}। ट्रांसफ़र से पहले बेचने वाला इन्हें भरे या रसीद दिखाए।',
  'an unknown amount': 'पता नहीं',
  'The fitness certificate ran out on {date}. Ask the seller to renew it.':
    'फ़िटनेस सर्टिफ़िकेट {date} को ख़त्म हो गया। बेचने वाले से इसे रिन्यू कराने को कहें।',
  'The insurance ran out on {date}. Arrange cover before you drive it.':
    'बीमा {date} को ख़त्म हो गया। चलाने से पहले बीमा कराएँ।',
  'Repairs may cost {min} to {max}. Have a mechanic confirm, then take it off the price.':
    'मरम्मत में {min} से {max} लग सकते हैं। मैकेनिक से पक्का करें और कीमत में से कम कराएँ।',
  'The asking price is {amount} above our estimate. Negotiate, or ask what justifies it.':
    'माँगी गई कीमत हमारे अनुमान से {amount} ज़्यादा है। मोलभाव करें या वजह पूछें।',
  'blacklist status': 'ब्लैकलिस्ट',
  'loan status': 'लोन',
  challans: 'चालान',
  insurance: 'बीमा',
  'Ask the RTO about {list}. The records did not say.': 'RTO से {list} के बारे में पूछें। रिकॉर्ड में यह नहीं मिला।',
  'This is a BH number. Unless you qualify for one yourself, the car needs a regular number in your state and you pay its road tax.':
    'यह BH नंबर है। अगर आप ख़ुद इसके पात्र नहीं हैं, तो गाड़ी को आपके राज्य का सामान्य नंबर लेना होगा और रोड टैक्स आप भरेंगे।',
  'The car moves from {from} to {to}. Get the NOC (Form 28) from its present RTO, and add {to} road tax and a new number to your budget.':
    'गाड़ी {from} से {to} जाएगी। मौजूदा RTO से NOC (फ़ॉर्म 28) लें, और {to} का रोड टैक्स व नए नंबर का ख़र्च जोड़ें।',
  'Delhi NCR restricts diesel cars over 10 years and petrol cars over 15. This car is about {age}. The rules change often, so ask the transport department before you buy.':
    'दिल्ली NCR में 10 साल से पुरानी डीज़ल और 15 साल से पुरानी पेट्रोल गाड़ियों पर रोक है। यह गाड़ी लगभग {age} साल की है। नियम बदलते रहते हैं, ख़रीदने से पहले परिवहन विभाग से पूछें।',
  'A private car is registered for 15 years. This one is due around {year}. Ask what renewal and the fitness test will cost.':
    'निजी गाड़ी का रजिस्ट्रेशन 15 साल का होता है। इसका समय {year} के आसपास पूरा होगा। रिन्यूअल और फ़िटनेस टेस्ट का ख़र्च पूछें।',
  'Have a mechanic inspect the car. No photos were checked for this report.':
    'गाड़ी मैकेनिक को दिखाएँ। इस रिपोर्ट में फ़ोटो की जाँच नहीं हुई।',
  'It has had {count} owners. Ask for service records from each.':
    'इसके {count} मालिक रह चुके हैं। सबके सर्विस रिकॉर्ड माँगें।',
  'Match the engine and chassis numbers on the car with the registration certificate.':
    'गाड़ी के इंजन और चेसिस नंबर RC से मिलाएँ।',
  'Ask for a valid PUC certificate, and have the seller close their FASTag.':
    'चालू PUC सर्टिफ़िकेट माँगें, और बेचने वाले से अपना FASTag बंद करने को कहें।',
  'Get Forms 29 and 30 signed by the seller, so the car can be transferred to you.':
    'बेचने वाले से फ़ॉर्म 29 और 30 पर साइन लें, ताकि गाड़ी आपके नाम हो सके।',
  'Do not buy this car yet': 'यह गाड़ी अभी न ख़रीदें',
  'Settle 1 thing before you pay': 'पैसे देने से पहले 1 बात निपटाएँ',
  'Settle {count} things before you pay': 'पैसे देने से पहले {count} बातें निपटाएँ',
  'Nothing bad found, but some records are missing': 'कुछ ग़लत नहीं मिला, पर कुछ रिकॉर्ड नहीं हैं',
  'No problems found in the records': 'रिकॉर्ड में कोई दिक़्क़त नहीं मिली',
  'Andaman and Nicobar Islands': 'अंडमान और निकोबार द्वीपसमूह', 'Andhra Pradesh': 'आंध्र प्रदेश', 'Arunachal Pradesh': 'अरुणाचल प्रदेश',
  Assam: 'असम', Bihar: 'बिहार', Chhattisgarh: 'छत्तीसगढ़', Chandigarh: 'चंडीगढ़',
  'Dadra and Nagar Haveli and Daman and Diu': 'दादरा और नगर हवेली और दमन और दीव', Delhi: 'दिल्ली', Goa: 'गोवा', Gujarat: 'गुजरात',
  'Himachal Pradesh': 'हिमाचल प्रदेश', Haryana: 'हरियाणा', Jharkhand: 'झारखंड', 'Jammu and Kashmir': 'जम्मू और कश्मीर',
  Karnataka: 'कर्नाटक', Kerala: 'केरल', Ladakh: 'लद्दाख', Lakshadweep: 'लक्षद्वीप', Maharashtra: 'महाराष्ट्र', Meghalaya: 'मेघालय',
  Manipur: 'मणिपुर', 'Madhya Pradesh': 'मध्य प्रदेश', Mizoram: 'मिज़ोरम', Nagaland: 'नागालैंड', Odisha: 'ओडिशा', Punjab: 'पंजाब',
  Puducherry: 'पुदुचेरी', Rajasthan: 'राजस्थान', Sikkim: 'सिक्किम', Telangana: 'तेलंगाना', 'Tamil Nadu': 'तमिलनाडु', Tripura: 'त्रिपुरा',
  Uttarakhand: 'उत्तराखंड', 'Uttar Pradesh': 'उत्तर प्रदेश', 'West Bengal': 'पश्चिम बंगाल',
};
