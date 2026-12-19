'use client';

import { useState } from 'react';
import type { Report } from '@/types';

export default function ReportActions({ report }: { report: Report }) {
  const [note, setNote] = useState('');

  const share = async () => {
    const url = `${window.location.origin}/shared/${report.share_token}`;
    // Phones get their own share sheet, computers get the link
    if (navigator.share && matchMedia('(pointer: coarse)').matches) {
      await navigator.share({ title: `ClearCar report ${report.vehicle_number}`, url }).catch(() => {});
      return;
    }
    await navigator.clipboard.writeText(url).then(
      () => setNote('Link copied. It leaves out your message to the seller.'),
      () => setNote(url)
    );
  };

  return (
    <div className="print:hidden lg:text-right">
      <div className="flex flex-wrap gap-3 lg:justify-end">
        <button type="button" onClick={() => window.print()} className="button">Print or Save PDF</button>
        {report.share_token && <button type="button" onClick={share} className="button-quiet">Share Report</button>}
      </div>
      <p role="status" className="mt-3 min-h-5 break-all text-sm">{note}</p>
    </div>
  );
}
