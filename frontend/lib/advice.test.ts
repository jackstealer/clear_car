import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import type { Report } from '@/types';
import { getAdvice } from './advice.ts';
import { hi } from './hi.ts';
import { STATE_NAMES } from './india.ts';
import { hindiMessage } from './seller.ts';
import { formatDate, formatLakh } from './utils.ts';

const today = new Date(2026, 11, 20);

function report(rto: object = {}, rest: object = {}): Report {
  return {
    vehicle_number: 'MH02AB1234',
    rto_data: {
      owner_count: 1, insurance_expiry: '2027-07-03', hypothecation: false, challan_count: 0,
      challan_amount: 0, blacklist_status: false, fitness_upto: '2035-01-01', ...rto,
    },
    damage_data: { total_detections: 0 },
    price_data: { verdict: 'fair', asking_price_inr: 500000, fair_price_inr: 500000 },
    ...rest,
  } as unknown as Report;
}

test('a clean car has nothing to settle', () => {
  const advice = getAdvice(report(), { today });
  assert.equal(advice.headline, 'No problems found in the records');
  assert.deepEqual(advice.fix, []);
});

test('problems are counted and the loan is named', () => {
  const advice = getAdvice(report({ hypothecation: true, challan_count: 2, challan_amount: 2000 }), { today });
  assert.equal(advice.headline, 'Settle 2 things before you pay');
  assert.match(advice.fix[0], /Form 35/);
  assert.match(advice.fix[1], /2 challans worth ₹2,000 on record/);
});

test('a blacklisted car is never called fine', () => {
  assert.equal(getAdvice(report({ blacklist_status: true }), { today }).headline, 'Do not buy this car yet');
});

test('missing records are not reported as clean', () => {
  const advice = getAdvice(report({ hypothecation: null, blacklist_status: null }), { today });
  assert.equal(advice.headline, 'Nothing bad found, but some records are missing');
  assert.match(advice.confirm[0], /blacklist status and loan status/);
});

test('day-first dates from Indian providers are read correctly', () => {
  assert.equal(formatDate('03-07-2027'), '3 Jul 2027');
  assert.equal(getAdvice(report({ insurance_expiry: '10-02-2027' }), { today }).fix.length, 0);
  assert.equal(getAdvice(report({ insurance_expiry: '10/12/2026' }), { today }).fix.length, 1);
  assert.equal(getAdvice(report({ insurance_expiry: '20-12-2026' }), { today }).fix.length, 0);
  assert.equal(formatDate('LIFETIME'), 'LIFETIME');
});

test('a car from another state needs its NOC and new road tax', () => {
  const moving = getAdvice(report(), { home: 'Karnataka', today }).confirm.join(' ');
  assert.match(moving, /from Maharashtra to Karnataka\. Get the NOC \(Form 28\)/);
  assert.doesNotMatch(getAdvice(report(), { home: 'Maharashtra', today }).confirm.join(' '), /NOC/);
  const bharat = getAdvice(report({}, { vehicle_number: '22BH1234AA' }), { home: 'Kerala', today }).confirm.join(' ');
  assert.match(bharat, /BH number/);
});

test('old cars get the Delhi NCR and 15-year warnings', () => {
  const old = (fuel_type: string, year: number, home: string) =>
    getAdvice(report({ fuel_type, year, registration_date: null }), { home, today }).confirm.join(' ');
  assert.match(old('Diesel', 2018, 'Delhi'), /over 10 years/);
  assert.doesNotMatch(old('Petrol', 2018, 'Delhi'), /over 10 years/);
  assert.doesNotMatch(old('Diesel', 2018, 'Kerala'), /over 10 years/);
  assert.match(old('Petrol', 2012, 'Kerala'), /due around 2027/);
});

test('the Hindi message never offers more than the asking price', () => {
  const price = (asking_price_inr: number) => ({ price_data: { verdict: 'fair', asking_price_inr, fair_price_inr: 500000 } });
  assert.match(hindiMessage(report({}, price(400000))), /ऑफ़र ₹4,00,000/);
  assert.match(hindiMessage(report({}, price(650000))), /ऑफ़र ₹5,00,000/);
});

test('every piece of advice has a Hindi version with the same values', () => {
  const code = readFileSync(join(import.meta.dirname, 'advice.ts'), 'utf8');
  const used = [...code.matchAll(/(?:\bt\(|[?:] )(?:'([^'\n]{6,})'|"([^"\n]{6,})")/g)].map((found) => found[1] ?? found[2]);
  assert.ok(used.length > 25);
  assert.deepEqual([...used, ...STATE_NAMES].filter((text) => !(text in hi)), []);
  const slots = (text: string) => [...new Set(text.match(/\{\w+\}/g))].sort();
  for (const [english, hindi] of Object.entries(hi)) assert.deepEqual(slots(hindi), slots(english), english);
});

test('prices read the Indian way', () => {
  assert.equal(formatLakh(650000), '₹6.5 lakh');
  assert.equal(formatLakh(12500000), '₹1.25 crore');
  assert.equal(formatLakh(85000), '₹85,000');
});
