'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getReport } from '@/lib/api';
import { Scan } from '@/components/stage/Stage';
import LoadingSpinner from '@/components/common/LoadingSpinner';
import { rememberReport } from '@/lib/recent';
import ReportView from '@/components/report/ReportView';
import Message from '@/components/report/Message';
import { Check } from 'lucide-react';

export default function ReportPage() {
  const params = useParams();
  const reportId = params.id as string;

  const { data: report, isLoading, error, refetch } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => getReport(reportId),
    refetchInterval: (query) => {
      if (query.state.data?.status !== 'processing') return false;
      // Most reports are ready in under a second; a photo check can take a minute
      return query.state.dataUpdateCount < 10 ? 400 : 2000;
    },
  });

  useEffect(() => {
    if (report?.status !== 'completed' || !report.trust_score) return;
    const { rto_data: rto } = report;
    rememberReport({
      id: report.report_id,
      number: report.vehicle_number,
      name: rto ? `${rto.make} ${rto.model}` : '',
      grade: report.trust_score.grade,
    });
  }, [report]);

  if (isLoading) {
    return (
      <div role="status" className="flex min-h-svh items-center gap-4 px-gutter">
        <LoadingSpinner />
        <p>Opening report…</p>
      </div>
    );
  }

  if (error) {
    return (
      <Message title={error.message}>
        <button type="button" onClick={() => refetch()} className="button">Load Again</button>
      </Message>
    );
  }

  if (!report) {
    return null;
  }

  if (report.status === 'processing') {
    const steps = [
      { label: 'Reading registration records', status: report.rto_data ? 'Done' : 'Working' },
      { label: 'Looking at the photos', status: report.damage_data || report.price_data ? 'Done' : report.rto_data ? 'Working' : 'Waiting' },
      { label: 'Estimating price and running costs', status: report.price_data ? 'Done' : 'Waiting' },
      { label: 'Writing the message to the seller', status: report.price_data ? 'Working' : 'Waiting' },
    ];
    return (
      <div className="px-gutter pb-24">
        <Scan number={report.vehicle_number} className="mb-12 h-[min(26rem,48svh)]" />
        <h1 className="text-title">{`Checking ${report.vehicle_number}`}</h1>
        <ol aria-live="polite" className="mt-10 max-w-[44rem]">
          {steps.map((step) => (
            <li key={step.label} className={`flex min-h-[4.5rem] items-center justify-between gap-6 border-t border-line ${step.status === 'Waiting' ? 'text-muted' : ''}`}>
              <span className="text-lg">{step.label}</span>
              <span className="flex items-center gap-3 text-sm">
                {step.status === 'Working' && <LoadingSpinner size="sm" />}
                {step.status === 'Done' && <Check size={18} aria-hidden="true" />}
                {step.status}
              </span>
            </li>
          ))}
        </ol>
      </div>
    );
  }

  if (report.status === 'failed') {
    return (
      <Message title="We could not complete this report">
        <p>{`Records for ${report.vehicle_number} are unavailable right now. Check the number or try again later.`}</p>
        <Link href="/check" className="button">Try Again</Link>
      </Message>
    );
  }

  return <ReportView report={report} />;
}
