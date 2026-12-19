'use client';

import { useState } from 'react';
import ReportActions from './ReportActions';
import { getAdvice } from '@/lib/advice';
import { STATE_NAMES, stateOf } from '@/lib/india';
import { hindiMessage } from '@/lib/seller';
import { formatDate, formatINR, formatLakh } from '@/lib/utils';
import type { Report } from '@/types';

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="grid break-inside-avoid gap-x-10 gap-y-5 border-t border-line py-10 lg:grid-cols-[15rem_1fr]">
      <h2 className="font-medium tracking-[-0.03em] text-2xl leading-tight">{title}</h2>
      <div>{children}</div>
    </section>
  );
}

function Checklist({ title, lang, items }: { title: string; lang: string; items: string[] }) {
  return (
    <div>
      <h3 className="font-medium">{title}</h3>
      <ul lang={lang} className="mt-3">
        {items.map((item) => (
          <li key={item} className="border-t border-line">
            {/* Ticks are for the buyer's own use while walking round the car */}
            <label className="flex cursor-pointer gap-4 py-3 leading-relaxed has-[:checked]:text-muted has-[:checked]:line-through">
              <input type="checkbox" className="mt-1 h-5 w-5 shrink-0 accent-[rgb(var(--hot))]" />
              {item}
            </label>
          </li>
        ))}
      </ul>
    </div>
  );
}

const verdicts = { overpriced: 'Overpriced', underpriced: 'Underpriced', fair: 'Fairly priced' };

export default function ReportView({ report }: { report: Report }) {
  const [lang, setLang] = useState<'en' | 'hi'>('en');
  const [copied, setCopied] = useState('');
  const origin = stateOf(report.vehicle_number);
  const [home, setHome] = useState(origin ?? '');
  const damage = report.damage_data?.unavailable ? null : report.damage_data;
  const { rto_data: rto, trust_score: trust, price_data: price, maintenance_data: upkeep } = report;
  const flag = (bad: boolean) => (bad ? 'font-medium text-danger' : 'text-success');

  const advice = getAdvice(report, { home, lang });
  const inHindi = lang === 'hi';
  // A shared report has no message, and must not get one built here either
  const message = report.negotiation_script && (inHindi ? hindiMessage(report) : report.negotiation_script);
  const details = rto && [rto.year, rto.color, rto.fuel_type, rto.vehicle_class, rto.rto_location === 'Unknown' ? origin : rto.rto_location].filter((item) => item && item !== 'Unknown').map((item) => String(item));

  return (
    <article className="px-gutter pb-24 pt-8">
      {rto?.is_mock && (
        <p role="note" className="mb-8 max-w-[44rem] border border-warning bg-panel/60 p-4 font-medium text-warning">
          {`Demo data: these are not real records for ${report.vehicle_number}. Do not use this report to buy a car.`}
        </p>
      )}

      <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
        <div>
          <p translate="no" className="mb-5 inline-block rounded-md bg-plate px-3 py-1 font-plate text-2xl tracking-[0.06em] text-black">{report.vehicle_number}</p>
          <h1 className="max-w-[18ch] text-[clamp(2.6rem,1.5rem+4vw,5rem)] leading-[0.95] tracking-[-0.05em]">{rto ? `${rto.make} ${rto.model}` : 'Vehicle report'}</h1>
          {details && <p className="mt-3">{details.join(', ')}</p>}
        </div>
        <ReportActions report={report} />
      </div>

      <section className="panel mt-12 grid gap-x-16 gap-y-8 p-6 sm:p-10 lg:grid-cols-[1fr_1.15fr]">
        <div>
          <h2 lang={lang} className="text-title">{advice.headline}</h2>
          {trust && (
            <p className="mt-6 text-lg tabular-nums">{`Grade ${trust.grade}, trust score ${trust.numeric_score} / 100`}</p>
          )}
          <label htmlFor="home-state" className="mt-8 block font-medium">I will register it in</label>
          <select
            id="home-state"
            value={home}
            onChange={(event) => setHome(event.target.value)}
            className="mt-3 h-12 w-full max-w-[20rem] rounded-xl border border-ink/40 bg-black print:bg-white px-3 text-ink"
          >
            {home === '' && <option value="">…</option>}
            {STATE_NAMES.map((state) => <option key={state} value={state}>{state}</option>)}
          </select>
          <p className="mt-6 font-medium print:hidden">Advice and seller message in</p>
          <div role="group" aria-label="Advice and message language" className="flex gap-6 print:hidden">
            {(['en', 'hi'] as const).map((code) => (
              <button
                key={code}
                type="button"
                lang={code}
                aria-pressed={lang === code}
                onClick={() => setLang(code)}
                className="min-h-11 border-b-2 border-transparent text-muted hover:text-ink aria-pressed:border-hot aria-pressed:font-medium aria-pressed:text-ink"
              >
                {code === 'hi' ? 'हिंदी' : 'English'}
              </button>
            ))}
            </div>
        </div>
        <div className="space-y-8">
          {advice.fix.length > 0 && <Checklist title="Settle first" lang={lang} items={advice.fix} />}
          <Checklist title="Check yourself" lang={lang} items={advice.confirm} />
        </div>
      </section>

      {trust && (
        <div className="relative my-14 grid items-end break-inside-avoid gap-x-16 gap-y-10 lg:grid-cols-[22vw_minmax(0,26rem)]">
          <p>
            <span className="block text-[clamp(8rem,20vw,16rem)] font-medium leading-[0.8] tracking-[-0.07em] text-hot">{trust.grade}</span>
            <span className="mt-8 block text-lg tabular-nums">{`Trust score ${trust.numeric_score} / 100`}</span>
          </p>
          <dl className="relative tabular-nums">
            {[
              { label: 'History', score: trust.rto_score, max: 30 },
              { label: damage ? 'Condition' : 'Condition (assumed, not checked)', score: trust.damage_score, max: 25 },
              { label: 'Price', score: trust.price_score, max: 25 },
              { label: 'Reliability', score: trust.maintenance_score, max: 20 },
            ].map((item) => (
              <div key={item.label} className="flex justify-between gap-6 border-t border-line py-3">
                <dt>{item.label}</dt>
                <dd>{item.score} / {item.max}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}

      <div className="max-w-[64rem]">
        {rto && (
          <Section title="Registration records">
            <dl className="[&>div]:flex [&>div]:justify-between [&>div]:gap-6 [&>div]:border-b [&>div]:border-line [&>div]:py-3 [&>div:first-child]:pt-0">
              <div><dt>Owners</dt><dd>{rto.owner_count ?? 'Unknown'}</dd></div>
              <div><dt>Registered</dt><dd>{formatDate(rto.registration_date)}</dd></div>
              <div><dt>Insurance valid until</dt><dd>{formatDate(rto.insurance_expiry)}</dd></div>
              <div><dt>Fitness valid until</dt><dd>{formatDate(rto.fitness_upto)}</dd></div>
              <div>
                <dt>Challans</dt>
                {rto.challan_count === null ? <dd>Unknown</dd> : (
                  <dd className={flag(rto.challan_count > 0)}>{rto.challan_count} ({formatINR(rto.challan_amount ?? 0)})</dd>
                )}
              </div>
              <div>
                <dt>Loan (hypothecation)</dt>
                {rto.hypothecation === null ? <dd>Unknown</dd> : (
                  <dd className={flag(rto.hypothecation)}>{rto.hypothecation ? 'Active loan' : 'Clear'}</dd>
                )}
              </div>
              <div>
                <dt>Blacklist</dt>
                {rto.blacklist_status === null ? <dd>Unknown</dd> : (
                  <dd className={flag(rto.blacklist_status)}>{rto.blacklist_status ? 'Blacklisted' : 'Clear'}</dd>
                )}
              </div>
            </dl>
            <p className="mt-5 leading-relaxed">
              Confirm it on the government site:{' '}
              <a href="https://vahan.parivahan.gov.in/nrservices/" target="_blank" rel="noopener noreferrer" className="text-link">Vehicle details</a>{', '}
              <a href="https://echallan.parivahan.gov.in/index/accused-challan" target="_blank" rel="noopener noreferrer" className="text-link">Challans</a>
            </p>
          </Section>
        )}

        {report.damage_data && (
          <Section title="Photos">
            {!damage ? (
              <p>Your photos could not be checked for damage. Have a mechanic inspect the car.</p>
            ) : (
              <>
                <h3 className="text-lg font-medium">
                  {damage.total_detections === 0 ? 'No damage seen in your photos'
                    : damage.total_detections === 1 ? '1 damaged area found'
                      : `${damage.total_detections} damaged areas found`}
                </h3>
                <p className="mt-2 max-w-[40rem] leading-relaxed">
                  {damage.total_detections > 0 && `${`Estimated repairs: ${formatINR(damage.total_repair_estimate_min)} to ${formatINR(damage.total_repair_estimate_max)}.`} `}
                  {damage.photos_checked < damage.annotated_photo_urls.length &&
                    `${`Only ${damage.photos_checked} of ${damage.annotated_photo_urls.length} photos show the car.`} `}
                  An automatic check can miss damage. Have a mechanic confirm.
                </p>
                {damage.total_detections > 0 && (
                  <ul className="mt-5">
                    {damage.detections_per_photo.flatMap((found, photo) => found.map((item, index) => (
                      <li key={`${photo}-${index}`} className="flex flex-wrap justify-between gap-x-6 border-t border-line py-3">
                        <span>
                          {`Photo ${photo + 1}`}: {item.severity} {item.class_name.replaceAll('_', ' ')}
                          {item.location && `, ${item.location}`}
                        </span>
                        <span className="tabular-nums">{`${formatINR(item.repair_cost_min)} to ${formatINR(item.repair_cost_max)}`}</span>
                      </li>
                    )))}
                  </ul>
                )}
                <div className="mt-5 grid grid-cols-2 gap-3 md:grid-cols-3">
                  {damage.annotated_photo_urls.map((url, index) => (
                    // eslint-disable-next-line @next/next/no-img-element -- inline data URL
                    <img key={index} src={url} alt={`Photo ${index + 1}`} className="w-full" />
                  ))}
                </div>
              </>
            )}
          </Section>
        )}

        {price && (
          <Section title="Estimated fair price">
            <p className="text-title tabular-nums">{formatLakh(price.fair_price_inr)}</p>
            {price.fair_price_inr >= 100_000 && <p className="mt-1 tabular-nums">{formatINR(price.fair_price_inr)}</p>}
            {price.asking_price_inr && (
              <p className={`mt-3 text-lg font-medium ${price.verdict === 'overpriced' ? 'text-danger' : price.verdict === 'underpriced' ? 'text-success' : ''}`}>
                {verdicts[price.verdict]}
                {price.verdict !== 'fair' && ` by ${Math.abs(price.asking_vs_market_pct ?? 0).toFixed(1)}%`}
                {` at ${formatINR(price.asking_price_inr)}`}
              </p>
            )}
            <p className="mt-3 text-muted">
              {price.confidence === 'low'
                ? 'Rough estimate from typical depreciation. No similar listings were available to compare.'
                : `Compared with ${price.similar_listings.length} similar listings.`}
            </p>
          </Section>
        )}

        {upkeep && (
          <Section title="Three years of upkeep">
            <p className="text-title tabular-nums">{formatINR(upkeep.total_3yr_cost)}</p>
            <dl className="mt-6 grid grid-cols-1 gap-x-8 tabular-nums sm:grid-cols-3">
              {[upkeep.yr1_cost, upkeep.yr2_cost, upkeep.yr3_cost].map((cost, index) => (
                <div key={index} className="flex justify-between border-t border-line py-3 sm:block">
                  <dt className="text-muted">{`Year ${index + 1}`}</dt>
                  <dd className="text-lg">{formatINR(cost)}</dd>
                </div>
              ))}
            </dl>
            {upkeep.known_faults.length > 0 && (
              <>
                <h3 className="mt-8 font-medium">Known faults of this model</h3>
                <ul className="mt-3">
                  {upkeep.known_faults.map((fault) => (
                    <li key={fault.description} className="flex flex-wrap justify-between gap-x-6 border-t border-line py-3">
                      <span>{fault.description}</span>
                      <span className="tabular-nums">{formatINR(fault.avg_fix_cost_inr)}</span>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </Section>
        )}

        {message && (
          <Section title="What to say to the seller">
            <p lang={inHindi ? 'hi' : 'en'} className="max-w-[44rem] whitespace-pre-wrap panel p-6 leading-relaxed">{message}</p>
            <div className="mt-5 flex flex-wrap gap-3 print:hidden">
              <a
                href={`https://wa.me/?text=${encodeURIComponent(message)}`}
                target="_blank"
                rel="noopener noreferrer"
                className="button"
              >
                Send on WhatsApp
              </a>
              <button
                type="button"
                onClick={() => navigator.clipboard.writeText(message).then(() => setCopied(message))}
                className="button-quiet min-w-[10.5rem]"
              >
                <span aria-live="polite">{copied === message ? 'Copied' : 'Copy Message'}</span>
              </button>
            </div>
          </Section>
        )}
      </div>
    </article>
  );
}
