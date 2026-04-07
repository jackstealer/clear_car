'use client';

import { useParams } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { getReport } from '@/lib/api';
import LoadingSpinner from '@/components/common/LoadingSpinner';
import HudLabel from '@/components/common/HudLabel';
import GlassCard from '@/components/common/GlassCard';
import StatusPill from '@/components/common/StatusPill';
import { formatINR, formatDate, getGradeColor } from '@/lib/utils';

export default function ReportPage() {
  const params = useParams();
  const reportId = params.id as string;

  const { data: report, isLoading, error, refetch } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => getReport(reportId),
    refetchInterval: (query) => {
      // Poll every 2 seconds if still processing
      return query.state.data?.status === 'processing' ? 2000 : false;
    },
  });

  if (isLoading) {
    return (
      <div className="min-h-screen pt-24 flex items-center justify-center">
        <div className="text-center">
          <LoadingSpinner size="lg" />
          <p className="mt-4 text-clearcar-muted">Loading report...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen pt-24">
        <div className="container mx-auto px-4 max-w-4xl">
          <GlassCard>
            <div className="text-center py-12">
              <p className="text-clearcar-danger text-lg mb-4">Failed to load report</p>
              <button
                onClick={() => refetch()}
                className="px-6 py-2 bg-clearcar-blue text-white rounded-lg"
              >
                Retry
              </button>
            </div>
          </GlassCard>
        </div>
      </div>
    );
  }

  if (!report) {
    return null;
  }

  // Processing state
  if (report.status === 'processing') {
    return (
      <div className="min-h-screen pt-24">
        <div className="container mx-auto px-4 max-w-4xl">
          <HudLabel section="INTELLIGENCE_SCAN" />
          
          <div className="space-y-6">
            {[
              { label: 'Checking RTO Records', status: report.rto_data ? 'complete' : 'scanning' },
              { label: 'Running Damage Detection', status: report.damage_data ? 'complete' : report.rto_data ? 'scanning' : 'queued' },
              { label: 'Comparing Market Prices', status: report.price_data ? 'complete' : report.damage_data ? 'scanning' : 'queued' },
              { label: 'Calculating Ownership Costs', status: report.maintenance_data ? 'complete' : report.price_data ? 'scanning' : 'queued' },
            ].map((step, index) => (
              <GlassCard key={index} className={step.status === 'scanning' ? 'border-clearcar-blue' : ''}>
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-mono text-sm uppercase tracking-wider mb-2">
                      {step.label}
                    </h3>
                    <StatusPill
                      status={step.status}
                      color={step.status === 'complete' ? 'green' : step.status === 'scanning' ? 'blue' : 'yellow'}
                    />
                  </div>
                  {step.status === 'scanning' && <LoadingSpinner size="sm" />}
                  {step.status === 'complete' && (
                    <div className="text-clearcar-success text-2xl">✓</div>
                  )}
                </div>
              </GlassCard>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // Completed state
  return (
    <div className="min-h-screen pt-24 pb-12">
      <div className="container mx-auto px-4 max-w-6xl">
        {/* Trust Score Hero */}
        {report.trust_score && (
          <div
            className="mb-12 p-12 rounded-xl text-center"
            style={{
              background: `linear-gradient(135deg, ${getGradeColor(report.trust_score.grade)}15, transparent)`,
            }}
          >
            <HudLabel section="TRUST_ANALYSIS" className="justify-center" />
            <div
              className="text-8xl font-display font-bold mb-4"
              style={{ color: getGradeColor(report.trust_score.grade) }}
            >
              {report.trust_score.grade}
            </div>
            <div className="text-xl font-mono text-clearcar-muted mb-8">
              TRUST SCORE: {report.trust_score.numeric_score}/100
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-3xl mx-auto">
              {[
                { label: 'History', score: report.trust_score.rto_score },
                { label: 'Condition', score: report.trust_score.damage_score },
                { label: 'Price', score: report.trust_score.price_score },
                { label: 'Reliability', score: report.trust_score.maintenance_score },
              ].map((item) => (
                <div key={item.label} className="bg-clearcar-card rounded-lg p-4">
                  <div className="text-xs text-clearcar-muted mb-2">{item.label}</div>
                  <div className="text-2xl font-mono font-bold text-clearcar-blue">
                    {item.score}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Vehicle Info */}
        {report.rto_data && (
          <GlassCard withBrackets className="mb-8">
            <HudLabel section="RTO_DATA" />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h2 className="font-display text-3xl font-bold mb-2">
                  {report.rto_data.year} {report.rto_data.make} {report.rto_data.model}
                </h2>
                <p className="text-clearcar-muted">{report.rto_data.color} • {report.rto_data.fuel_type}</p>
              </div>
              <div className="space-y-3 font-mono text-sm">
                <div className="flex justify-between">
                  <span className="text-clearcar-muted">Owners:</span>
                  <span>{report.rto_data.owner_count}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-clearcar-muted">Insurance:</span>
                  <span>{formatDate(report.rto_data.insurance_expiry)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-clearcar-muted">Challans:</span>
                  <span className={report.rto_data.challan_count > 0 ? 'text-clearcar-danger' : 'text-clearcar-success'}>
                    {report.rto_data.challan_count} ({formatINR(report.rto_data.challan_amount)})
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-clearcar-muted">Hypothecation:</span>
                  <span className={report.rto_data.hypothecation ? 'text-clearcar-danger' : 'text-clearcar-success'}>
                    {report.rto_data.hypothecation ? 'Active Loan' : 'Clear'}
                  </span>
                </div>
              </div>
            </div>
          </GlassCard>
        )}

        {/* Price Data */}
        {report.price_data && (
          <GlassCard withBrackets className="mb-8">
            <HudLabel section="PRICE_INTEL" />
            <div className="text-center mb-6">
              <div className="text-sm text-clearcar-muted mb-2">FAIR MARKET PRICE</div>
              <div className="text-5xl font-display font-bold text-clearcar-blue mb-4">
                {formatINR(report.price_data.fair_price_inr)}
              </div>
              {report.price_data.asking_price_inr && (
                <div className={`inline-block px-4 py-2 rounded-full text-sm font-mono ${
                  report.price_data.verdict === 'overpriced' ? 'bg-clearcar-danger/20 text-clearcar-danger' :
                  report.price_data.verdict === 'underpriced' ? 'bg-clearcar-success/20 text-clearcar-success' :
                  'bg-clearcar-blue/20 text-clearcar-blue'
                }`}>
                  {report.price_data.verdict.toUpperCase()}
                  {report.price_data.asking_vs_market_pct && ` BY ${Math.abs(report.price_data.asking_vs_market_pct).toFixed(1)}%`}
                </div>
              )}
            </div>
          </GlassCard>
        )}

        {/* Maintenance */}
        {report.maintenance_data && (
          <GlassCard withBrackets className="mb-8">
            <HudLabel section="COST_FORECAST" />
            <div className="text-center mb-6">
              <div className="text-sm text-clearcar-muted mb-2">3-YEAR OWNERSHIP COST</div>
              <div className="text-4xl font-display font-bold mb-6">
                {formatINR(report.maintenance_data.total_3yr_cost)}
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-clearcar-card rounded-lg p-4">
                  <div className="text-xs text-clearcar-muted mb-2">Year 1</div>
                  <div className="text-xl font-mono">{formatINR(report.maintenance_data.yr1_cost)}</div>
                </div>
                <div className="bg-clearcar-card rounded-lg p-4">
                  <div className="text-xs text-clearcar-muted mb-2">Year 2</div>
                  <div className="text-xl font-mono">{formatINR(report.maintenance_data.yr2_cost)}</div>
                </div>
                <div className="bg-clearcar-card rounded-lg p-4">
                  <div className="text-xs text-clearcar-muted mb-2">Year 3</div>
                  <div className="text-xl font-mono">{formatINR(report.maintenance_data.yr3_cost)}</div>
                </div>
              </div>
            </div>
          </GlassCard>
        )}

        {/* Negotiation Script */}
        {report.negotiation_script && (
          <GlassCard withBrackets className="whatsapp-card">
            <HudLabel section="DEALBOT_AI" />
            <h3 className="font-display text-xl font-bold mb-4">Your Negotiation Advantage</h3>
            <div className="bg-clearcar-card rounded-lg p-6 mb-4 font-mono text-sm whitespace-pre-wrap">
              {report.negotiation_script}
            </div>
            <button
              onClick={() => navigator.clipboard.writeText(report.negotiation_script || '')}
              className="w-full py-3 whatsapp-button rounded-lg font-mono text-sm uppercase tracking-wider"
            >
              Copy & Send on WhatsApp
            </button>
          </GlassCard>
        )}
      </div>
    </div>
  );
}
