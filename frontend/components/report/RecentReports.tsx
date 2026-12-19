'use client';

import Link from 'next/link';
import { forgetReports, useRecentReports } from '@/lib/recent';

export default function RecentReports() {
  const reports = useRecentReports();
  if (reports.length === 0) return null;

  return (
    <section className="relative mt-20 max-w-[36rem]">
      <div className="flex items-baseline justify-between gap-6">
        <h2 className="font-medium tracking-[-0.03em] text-2xl">Your recent reports</h2>
        <button type="button" onClick={forgetReports} className="text-link min-h-11 text-sm">Clear List</button>
      </div>
      <ul className="mt-3">
        {reports.map((report) => (
          <li key={report.id} className="border-t border-line">
            <Link href={`/report/${report.id}`} className="grid min-h-[3.75rem] grid-cols-[1fr_auto] items-center gap-6 py-2 transition-colors duration-200 hover:bg-panel/50">
              <span>
                <span translate="no" className="font-medium">{report.number}</span>
                {report.name && <span className="block text-sm text-muted">{report.name}</span>}
              </span>
              <span className="font-medium tracking-[-0.03em] text-3xl" aria-label={`Grade ${report.grade}`}>{report.grade}</span>
            </Link>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-sm text-muted">Kept in this browser only.</p>
    </section>
  );
}
