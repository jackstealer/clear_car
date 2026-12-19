'use client';

import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import LoadingSpinner from '@/components/common/LoadingSpinner';
import Message from '@/components/report/Message';
import ReportView from '@/components/report/ReportView';
import { getSharedReport } from '@/lib/api';

export default function SharedReportPage() {
  const { token } = useParams<{ token: string }>();
  const { data: report, error } = useQuery({
    queryKey: ['shared-report', token],
    queryFn: () => getSharedReport(token),
  });

  if (error) {
    return (
      <Message title={error.message}>
        <p>Ask the person who sent it for a new link, or check the car yourself.</p>
        <Link href="/check" className="button">Check a Car</Link>
      </Message>
    );
  }
  if (!report) {
    return (
      <div role="status" className="flex min-h-svh items-center gap-4 px-gutter">
        <LoadingSpinner />
        <p>Opening report…</p>
      </div>
    );
  }
  return <ReportView report={report} />;
}
