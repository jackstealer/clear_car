import type { Report } from '@/types';
import { translate, type Lang } from './i18n.ts';
import { isBharatSeries, NCR_STATES, stateOf } from './india.ts';
import { formatDate, formatINR, parseDate } from './utils.ts';

export interface Advice {
  headline: string;
  /** Problems to settle before paying, most serious first */
  fix: string[];
  /** Things the report could not confirm, so the buyer has to */
  confirm: string[];
}

interface Options {
  /** State the buyer will register the car in */
  home?: string | null;
  lang?: Lang;
  today?: Date;
}

/** Turns the report into what the buyer should do next. */
export function getAdvice(report: Report, { home = null, lang = 'en', today = new Date() }: Options = {}): Advice {
  const { rto_data: rto, damage_data: damage, price_data: price } = report;
  const t = (text: string, values?: Record<string, string | number>) => translate(lang, text, values);
  const fix: string[] = [];
  const confirm: string[] = [];
  const unknown: string[] = [];
  const expired = (value: string | null) => {
    const date = parseDate(value);
    return date !== null && date.getTime() < today.getTime() - 86_400_000; // valid through its last day
  };

  if (rto?.blacklist_status) fix.push(t('The car is blacklisted. The seller has to clear this with the RTO first.'));
  if (rto?.hypothecation) fix.push(t("A loan is still open on the car. Get the lender's no objection certificate and signed Form 35."));
  if (rto?.challan_count) {
    fix.push(t(
      rto.challan_count === 1
        ? '1 challan worth {amount} on record. Ask the seller to pay it, or show the receipt, before the transfer.'
        : '{count} challans worth {amount} on record. Ask the seller to pay them, or show the receipts, before the transfer.',
      { count: rto.challan_count, amount: rto.challan_amount ? formatINR(rto.challan_amount) : t('an unknown amount') }
    ));
  }
  if (rto && expired(rto.fitness_upto)) fix.push(t('The fitness certificate ran out on {date}. Ask the seller to renew it.', { date: formatDate(rto.fitness_upto, lang) }));
  if (rto && expired(rto.insurance_expiry)) fix.push(t('The insurance ran out on {date}. Arrange cover before you drive it.', { date: formatDate(rto.insurance_expiry, lang) }));
  if (damage && !damage.unavailable && damage.total_detections > 0) {
    fix.push(t('Repairs may cost {min} to {max}. Have a mechanic confirm, then take it off the price.', {
      min: formatINR(damage.total_repair_estimate_min), max: formatINR(damage.total_repair_estimate_max),
    }));
  }
  if (price?.verdict === 'overpriced' && price.asking_price_inr) {
    fix.push(t('The asking price is {amount} above our estimate. Negotiate, or ask what justifies it.', {
      amount: formatINR(price.asking_price_inr - price.fair_price_inr),
    }));
  }

  if (!rto || rto.blacklist_status === null) unknown.push(t('blacklist status'));
  if (!rto || rto.hypothecation === null) unknown.push(t('loan status'));
  if (!rto || rto.challan_count === null) unknown.push(t('challans'));
  if (!rto || rto.insurance_expiry === null) unknown.push(t('insurance'));
  if (unknown.length > 0) {
    confirm.push(t('Ask the RTO about {list}. The records did not say.', { list: new Intl.ListFormat(`${lang}-IN`).format(unknown) }));
  }

  // Moving between states
  const origin = stateOf(report.vehicle_number);
  if (isBharatSeries(report.vehicle_number)) {
    confirm.push(t('This is a BH number. Unless you qualify for one yourself, the car needs a regular number in your state and you pay its road tax.'));
  } else if (home && origin && home !== origin) {
    confirm.push(t('The car moves from {from} to {to}. Get the NOC (Form 28) from its present RTO, and add {to} road tax and a new number to your budget.', {
      from: t(origin), to: t(home),
    }));
  }

  // Age limits
  const registered = parseDate(rto?.registration_date ?? null)?.getFullYear() ?? rto?.year;
  if (registered) {
    const age = today.getFullYear() - registered;
    const limit = /diesel/i.test(rto?.fuel_type ?? '') ? 10 : 15;
    const electric = /electric|^ev$/i.test(rto?.fuel_type ?? '');
    if (!electric && age >= limit - 2 && (NCR_STATES.includes(home ?? '') || origin === 'Delhi')) {
      confirm.push(t('Delhi NCR restricts diesel cars over 10 years and petrol cars over 15. This car is about {age}. The rules change often, so ask the transport department before you buy.', { age }));
    }
    if (age >= 13) {
      confirm.push(t('A private car is registered for 15 years. This one is due around {year}. Ask what renewal and the fitness test will cost.', { year: registered + 15 }));
    }
  }

  if (!damage || damage.unavailable) confirm.push(t('Have a mechanic inspect the car. No photos were checked for this report.'));
  if (rto?.owner_count && rto.owner_count > 2) confirm.push(t('It has had {count} owners. Ask for service records from each.', { count: rto.owner_count }));
  confirm.push(t('Match the engine and chassis numbers on the car with the registration certificate.'));
  confirm.push(t('Ask for a valid PUC certificate, and have the seller close their FASTag.'));
  confirm.push(t('Get Forms 29 and 30 signed by the seller, so the car can be transferred to you.'));

  const headline = rto?.blacklist_status ? t('Do not buy this car yet')
    : fix.length === 1 ? t('Settle 1 thing before you pay')
      : fix.length > 1 ? t('Settle {count} things before you pay', { count: fix.length })
        : unknown.length > 0 ? t('Nothing bad found, but some records are missing')
          : t('No problems found in the records');

  return { headline, fix, confirm };
}
