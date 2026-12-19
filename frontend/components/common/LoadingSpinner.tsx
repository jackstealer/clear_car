export default function LoadingSpinner({ size = 'md' }: { size?: 'sm' | 'md' }) {
  return <span aria-hidden="true" className={`spinner inline-block ${size === 'sm' ? 'h-5 w-5' : 'h-10 w-10'}`} />;
}
